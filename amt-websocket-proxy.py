#!/usr/bin/python3

import base64
import re
import requests
import urllib3
from datetime import datetime
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from urllib3.exceptions import InsecureRequestWarning

SERVER_ADDRESS = ('0.0.0.0', 8880)

urllib3.disable_warnings(InsecureRequestWarning)

class RequestHandler(SimpleHTTPRequestHandler):
    def do_POST(self):
        self.do_GET()

    def do_GET(self):
        parsed_url = urlparse(self.path)
        query_params = parse_qs(parsed_url.query)
        auth_header = self.headers.get('Authorization', None)
        if auth_header is None:
            # forces auth dialog in case you are testing from a browser
            self.send_response(401)
            self.send_header('WWW-Authenticate', f'Basic realm=AMT Credentials')
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(b'Unauthorized')
            return
        elif parsed_url.path != '/amtproxy':
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"404 Only /amtproxy is allowed")
            return
        elif 'cmd' not in query_params or query_params['cmd'][0] not in ('state', 'start', 'stop'):
            self.send_response(403)
            self.end_headers()
            self.wfile.write(b"403 Missing cmd={state,start,stop} query parameter")
            return
        elif 'host' not in query_params:
            self.send_response(403)
            self.end_headers()
            self.wfile.write(b"403 Missing host=<fqdn/ip> query parameter")
            return
        elif 'port' not in query_params or query_params['port'][0] not in ('16992', '16993'):
            self.send_response(403)
            self.end_headers()
            self.wfile.write(b"403 Missing port={16992,16993} query parameter")
            return
        cmd = query_params['cmd'][0]
        host = query_params['host'][0]
        port = query_params['port'][0]
        auth_base64 = auth_header.split(" ")[1] # removes "^Basic "
        username, password = base64.b64decode(auth_base64).decode('utf-8').split(":")
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(b"Date: " + bytes(datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 'ascii') + b"</br>")
        self.wfile.write(b"Cmd: " + bytes(cmd, 'ascii') + b"</br>")
        self.wfile.write(b"Host: " + bytes(host, 'ascii') + b"</br>")
        self.wfile.write(b"Port: " + bytes(port, 'ascii') + b"</br>")
        self.wfile.write(b"Username: " + bytes(username, 'ascii') + b"</br>")

        if port == '16992':
            url_prefix = 'http://' + host + ':' + '16992'
        else:
            url_prefix = 'https://' + host + ':' + '16993'

        r = requests.get(url_prefix + '/remote.htm',
                auth=requests.auth.HTTPDigestAuth(username, password),
                verify=False)
        state = re.findall('\n<td class=r1><p>Power state: (\\w+)</p></td>\n', r.text)[0]
        t = re.findall('\n<INPUT TYPE=hidden NAME="t" value="([^"]+)">\n', r.text)[0]

        if cmd == 'state':
            self.wfile.write(b"Power State: " + bytes(state, 'ascii') + b"</br>")
        elif cmd == 'start':
            r = requests.post(url_prefix + '/remoteform',
                    data={'t': t, 'amt_html_rc_radio_group': 2, 'amt_html_rc_boot_special': 1 },
                    auth=requests.auth.HTTPDigestAuth(username, password),
                    verify=False)
        elif cmd == 'stop':
            r = requests.post(url_prefix + '/remoteform',
                    data={'t': t, 'amt_html_rc_radio_group': 1, 'amt_html_rc_boot_special': 1 },
                    auth=requests.auth.HTTPDigestAuth(username, password),
                    verify=False)
        self.wfile.write(b"Status code from AMT call: " + bytes(str(r.status_code), 'ascii') + b"</br>")


with ThreadingHTTPServer(SERVER_ADDRESS, RequestHandler) as server:
    server.serve_forever()

