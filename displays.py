import hid
import sys
import time
#
#   Usage:
#   python3 <script> <action>
#
#   Actions:
#       on      Init, turn on the displays
#       off     turn off the displays
#
#

ACT_TURNON = 1
ACT_TURNOFF = 2
ACT_SETSCALER = 3
ACT_REFRATE = 4
ACT_BAR = 5
ACT_BRIGHTNESS = 6
ACT_TEST = 7
action = ACT_TURNON

if len(sys.argv) > 1:
    if(sys.argv[1] == "on"):
        action = ACT_TURNON
    if(sys.argv[1] == "off"):
        print("This doesn't work!")
        action = ACT_TURNOFF
    if(sys.argv[1] == "scaler"):
        action = ACT_SETSCALER
    if(sys.argv[1] == "bar"):
        action = ACT_BAR
    if(sys.argv[1] == "hz"):
        action = ACT_REFRATE
    if(sys.argv[1] == "bl"):
        action = ACT_BRIGHTNESS
    if(sys.argv[1] == "test"):
        action = ACT_TEST

h = hid.device()
h.open(0x0483, 0x0101)

def tryRead(h, id = 2, len = 8):
    try:
        return h.get_feature_report(id,len)
    except:
        return None
      

def sendCmd(h, cmd : bytes, overrides : list[(int,bytes)] = []):
    cmdPrefix = b'\xf0\x00\x00'
    cmd = cmdPrefix + cmd
    padLength = 64 - len(cmd)
    cmd = cmd + b''.join([b'\0' for x in range(padLength)])
    cmd = bytearray(cmd)
    #print(cmd)
    for idx,val in overrides:
        #print(cmd[idx])
        #print(val)
        cmd[idx] = val
    print(h.send_feature_report(cmd))

ReportString1 = b'\x02\x00\x00\x20\x13\xe8\x03'
ReportString2 = b'\x02\x00\x00\x20\x01\xe8\x03' # 2nd param is 1000
ReportString4 = b'\x02\x00\x00\x20\x00\xe8\x03' # 2nd param is 1000
ReportString3 = b'\x11\x00\x00\x0b\x10\x27' # param? is 10000

CmdKeepAlive = b'\x0d'
CmdParallelProjectionOff = b'\x13'
CmdInit2 = b'\x0c'  # has some additional data in the padding
CmdPower = b'\x1e'  # has one bit set in the padding
CmdRefreshRate = b'\x1b'    # refresh rate in byte 49 in hz
CmdEnableScaler = b'\x19'   # bool in byte 35
CmdLightbarOn = b'\x17'
CmdLightbarOff = b'\x1a'
CmdBrightness = b'\x08'
CmdReboot = b'\x03'

print("Manufacturer: %s" % h.get_manufacturer_string())
print("Product: %s" % h.get_product_string())
print("Serial No: %s" % h.get_serial_number_string())
h.set_nonblocking(1)
#print(h.get_feature_report(0,8))

def init():
    tryRead(h,9,57)
    tryRead(h,9,57)
    tryRead(h,9,57)
    tryRead(h,4,9)
    tryRead(h,3,70)
    print(tryRead(h))   # poll
    print(h.send_feature_report(ReportString1))
    print(tryRead(h))
    print(tryRead(h))
    print(h.send_feature_report(ReportString4))
    print(tryRead(h))
    print(tryRead(h))
    print(h.send_feature_report(ReportString4))
    print(tryRead(h))
    print(h.send_feature_report(ReportString3))
    print(tryRead(h))
    print(tryRead(h, 240, 64))
    print(tryRead(h, 240, 64))
    sendCmd(h, CmdInit2, [(36, 0x18), (37, 0xf6)])    # param: 63000
    sendCmd(h, CmdParallelProjectionOff)
    sendCmd(h, CmdKeepAlive)
    #sendCmd(h, CmdInit2)    # currently not adding the additional data (see pcap)
    
    # keepalive
    # keepalive

def setPower(on : bool = True):
    sendCmd(h, CmdPower, [(55, 1 if on else 0)])    # bit needs to be set, but sending with 0 again doesn't turn it off

def setRefreshRate(hz : int = 90):
    sendCmd(h, CmdRefreshRate, [(49, hz)])

def setBrightness(brightness : int = 90):
    sendCmd(h, CmdBrightness, [(30, brightness)])

def setEnableScaler(on : bool = True):
    sendCmd(h, CmdEnableScaler, [(35, 1 if on else 0)])

def setEnableLightbar(on : bool = True):
    if on:
        sendCmd(h, CmdLightbarOn)
    else:
        sendCmd(h, CmdLightbarOff)

def setBrightness(brightness : int = 50):
    sendCmd(h, CmdBrightness, [(30, brightness)])

#print(tryRead(h, 17, 6))   
#print(h.send_feature_report(ReportString3))    # whatever this does
#sendCmd(h, CmdKeepAlive)
# there's one packet being sent with ReportID 17, then a keepalive on 240 again
# then there's a ton of data on interface 1 (URB_INTERRUPT in)

def keepaliveLoop(h):
    while(True):
        sendCmd(h, CmdKeepAlive)
        print(h.send_feature_report(ReportString3))
        time.sleep(1)

if action == ACT_TURNON:
    init()
    setPower(True)
    setEnableLightbar(True)
    keepaliveLoop(h)
    

if action == ACT_TURNOFF:
    setPower(False)

if action == ACT_SETSCALER:
    if(len(sys.argv) < 3) or (sys.argv[2] != "on" and sys.argv[2] != "off"):
        print("Usage: scaler <on|off>")
    opt = 0
    if sys.argv[2] == "on":
        opt = 1
    setEnableScaler(opt)
    print(f"Scaler enabled: {opt}")

if action == ACT_REFRATE:
    if(len(sys.argv) < 3):
        print("Usage: hz <refreshrate in hz>")
    opt = int(sys.argv[2])
    setRefreshRate(opt)
    print(f"Refresh rate set to: {opt}")

if action == ACT_BRIGHTNESS:
    if(len(sys.argv) < 3):
        print("Usage: bl <brightness in %>")
    opt = int(sys.argv[2])
    setBrightness(opt)
    print(f"Brightness set to: {opt}")

if action == ACT_BAR:
    if(len(sys.argv) < 3) or (sys.argv[2] != "on" and sys.argv[2] != "off"):
        print("Usage: bar <on|off>")
    opt = False
    if sys.argv[2] == "on":
        opt = True
    setEnableLightbar(opt)
    print(f"Lightbar enabled: {opt}")

if action == ACT_TEST:
    print("test stuff")
    #sendCmd(h, b'\x0c', [(0x24, 120)])
    #print(h.send_feature_report(ReportString3))
    #print(tryRead(h, 240, 64))
    sendCmd(h,CmdReboot)