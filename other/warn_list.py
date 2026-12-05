"""Read a DTU's alarm list over the LAN (command 0xA304, as S-Miles' local mode does).
Diagnostic only, not used by the app. Not in the Homey build (other/ is in .homeyignore).

Usage:  pip install hoymiles-wifi==0.7.4
        python other/warn_list.py <dtu-ip>

The request carries only the time, offset and page number. It changes no settings.
Caveat: the DTU may drop alarms from its queue after a local read, before they reach
the S-Miles cloud. Check S-Miles afterwards.
Tested 2026-12-05 on two DTUs (HMS-2000DW-4T, unencrypted): both answered with an empty list.
Code names: code % 512 is the id in S-Miles' prod_warn.json table."""
import asyncio
import sys
from datetime import datetime

from google.protobuf.json_format import MessageToDict
from hoymiles_wifi.const import CMD_W_INFO_RES_DTO, OFFSET
from hoymiles_wifi.dtu import DTU
from hoymiles_wifi.protobuf import WarnData_pb2


async def main(ip: str) -> None:
    dtu = DTU(ip, timeout=10)
    page, pages = 0, 1
    while page < pages:
        req = WarnData_pb2.WarnResDTO()
        req.ymd_hms = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        req.offset = OFFSET
        req.time = int(datetime.now().timestamp())
        req.package_now = page
        res = await dtu.async_send_request(CMD_W_INFO_RES_DTO, req, WarnData_pb2.WarnReqDTO)
        if res is None:
            print(f"page {page}: no response")
            return
        d = MessageToDict(res, preserving_proto_field_name=True)
        warns = d.pop("warns", [])
        print(f"page {page}: {d}")
        for w in warns:
            code = int(w.get("code", 0))
            st = int(w.get("s_time", 0))
            print(f"  pv_sn={w.get('pv_sn')} code={code} (0x{code:04X}, id={code % 512}, "
                  f"bits15-14={(code & 0xC000) >> 14}) num={w.get('num')} "
                  f"start={datetime.fromtimestamp(st) if st > 1e9 else st} "
                  f"end={w.get('e_time')} d1={w.get('w_data1')} d2={w.get('w_data2')}")
        pages = max(int(d.get("package_nub", 1) or 1), 1)
        page += 1


asyncio.run(main(sys.argv[1]))
