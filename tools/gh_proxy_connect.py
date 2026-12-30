# -*- coding: utf-8 -*-
"""
本地 CONNECT 代理：github.com 被 DNS 污染，把 github.com:443 隧道到真实 IP 20.205.243.166，
其他域名直连。供 git / gh 通过 HTTPS_PROXY=http://127.0.0.1:8899 使用（临时工具，用完即关）。
"""
import select
import socket
import threading

LISTEN = ("127.0.0.1", 8899)
# github.com 候选真实 IP（按序尝试，逐个可能被干扰）
REAL = {"github.com": [("20.27.177.113", 443), ("20.205.243.166", 443)]}


def pump(a, b):
    try:
        while True:
            r, _, _ = select.select([a, b], [], [], 120)
            if not r:
                break
            for s in r:
                data = s.recv(65536)
                if not data:
                    return
                (b if s is a else a).sendall(data)
    except OSError:
        pass
    finally:
        for s in (a, b):
            try:
                s.close()
            except OSError:
                pass


def handle(conn):
    try:
        conn.settimeout(10)
        req = conn.recv(4096)
        line = req.split(b"\r\n")[0].decode("latin-1")
        hostport = line.split(" ")[1]
        host, port = hostport.rsplit(":", 1)
        candidates = REAL.get(host, [(host, int(port))])
        upstream = None
        for addr in candidates:
            try:
                upstream = socket.create_connection(addr, timeout=10)
                break
            except OSError:
                continue
        if upstream is None:
            raise OSError("no route for %s" % host)
        conn.sendall(b"HTTP/1.1 200 Connection Established\r\n\r\n")
        pump(conn, upstream)
    except Exception:
        try:
            conn.close()
        except OSError:
            pass


def main():
    srv = socket.socket()
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(LISTEN)
    srv.listen(32)
    print("gh-proxy-connect listening on %s:%d (github.com -> %s)" % (*LISTEN, REAL["github.com"][0]))
    while True:
        conn, _ = srv.accept()
        threading.Thread(target=handle, args=(conn,), daemon=True).start()


if __name__ == "__main__":
    main()
