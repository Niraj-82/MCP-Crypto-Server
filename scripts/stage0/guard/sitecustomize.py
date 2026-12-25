# Reject all outbound IP socket connects while running baseline tests.
import socket
_original_connect = socket.socket.connect
_original_connect_ex = socket.socket.connect_ex
def _check(sock, address):
    if sock.family in (socket.AF_INET, socket.AF_INET6):
        raise OSError("Stage 0 baseline: outbound socket disabled")
def connect(self, address):
    _check(self, address)
    return _original_connect(self, address)
def connect_ex(self, address):
    _check(self,address)
    return _original_connect_ex(self,address)
socket.socket.connect = connect
socket.socket.connect_ex = connect_ex
