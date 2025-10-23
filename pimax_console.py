import hid
import sys
import time
import threading

#
#
#   Usage: pimax_console.py [timeout in ms]
#       the default timeout is 250ms, which seems to work pretty well
#

class PimaxDebug:

    def __init__(self):
        

        en = hid.enumerate(vendor_id = 0x0483, product_id = 0x0101)
        dev_path = None
        for dev in en:
            if dev['interface_number'] == 1:
                dev_path = dev['path']

        if dev_path is None:
            print("Could not find Interface 2")
            return None

        self.h = hid.device()
        self.h.open_path(dev_path)

    def sendCmd(self, cmd : bytes):
        cmdPrefix = b'\xef\x00\x00'
        cmd = cmdPrefix + cmd
        padLength = 64 - len(cmd)
        cmd = cmd + b''.join([b'\0' for x in range(padLength)])
        cmd = bytearray(cmd)
        self.h.send_feature_report(cmd)


    def getString(self, dat : list[int]) -> str:
        return "".join(["" if x == 0 else chr(x) for x in dat])

    def read(self, timeout : int = 250) -> str:
        result = ""
        while True:
            dat = self.h.read(64,timeout)
            #print(dat)
            if len(dat) == 0:
                break
            result += self.getString(dat[3:])
            break
        return result
    
    def send(self, cmd : str):
        #print(f"sending command {cmd.encode('ascii')}")
        self.sendCmd(cmd.encode(encoding='ascii'))

timeout = 250
if len(sys.argv) > 1:
    timeout = int(sys.argv[1])


deb = PimaxDebug()
run = True
def recvLoop(device : PimaxDebug):
    while run:
        res = deb.read(timeout)
        if res != "":
            print(res, end="")

recvThread = threading.Thread(target=recvLoop, name="Receive Thread", args=(deb,))
recvThread.start()
try:
    while run:
        print("> ", end="")
        sys.stdout.flush()
        cmd = sys.stdin.readline().replace('\r', '').replace('\n', '\r\n')
        if cmd[-1] != "\n":
            cmd += "\r\n"
        deb.send(cmd)
except:
    run = False
    recvThread.join()
    exit(0)