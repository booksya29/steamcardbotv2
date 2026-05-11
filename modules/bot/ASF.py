import os
from modules.base_dir import BASE_DIR

asf_path = os.path.abspath('C:\\Users\\ublud\\OneDrive\\Desktop\\ASF-win-x64\\ArchiSteamFarm.exe')
async def asf_start():
    os.startfile(asf_path)
