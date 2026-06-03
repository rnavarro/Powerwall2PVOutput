#!/usr/bin/env python
import time
import datetime
import PW_Helper as hlp
import PW_Config as cfg

hlp.setup_logging(cfg.log_file)
logger = hlp.logging.getLogger(__name__)
logger.info('Start PVOutput simple')

ssn = None

while True:
    try:
        if not ssn:
            ssn = hlp.getSession(cfg.PowerwallIP, cfg.PowerwallEmail, cfg.PowerwallPassword)
        lpvPower=[]
        lpvAdjustedPower=[]
        lpvVoltage=[]
        lpvBatteryFlow=[]
        lpvLoadPower=[]
        lpvSitePower=[]
        lpvLoadVoltage=[]
        lpvSOC=[]
        i=0

        while i<60:
            pw=hlp.getPowerwallData(cfg.PowerwallIP, ssn)
            soc=hlp.getPowerwallSOCData(cfg.PowerwallIP, ssn)
            if (pw!=False and soc!=False):
                lpvPower.append(float(pw['solar']['instant_power']))
                lpvAdjustedPower.append(float(pw['solar']['instant_power']) + float(pw['battery']['instant_power']))
                lpvVoltage.append(float(pw['solar']['instant_average_voltage']))
                lpvBatteryFlow.append(float(pw['battery']['instant_power']))
                lpvLoadPower.append(float(pw['load']['instant_power']))
                lpvSitePower.append(float(pw['site']['instant_power']))
                lpvLoadVoltage.append(float(pw['load']['instant_average_voltage']))
                lpvSOC.append(float(soc['percentage']))
            else:
                logger.info('No data received, retrying')
            i=i+1
            time.sleep(5)

        if (len(lpvPower)!=0):
            pvPower=hlp.avg(lpvPower)
            pvAdjustedPower=hlp.avg(lpvAdjustedPower)
            pvVoltage=hlp.avg(lpvVoltage)
            pvBatteryFlow=hlp.avg(lpvBatteryFlow)
            pvLoadPower=hlp.avg(lpvLoadPower)
            pvSitePower=hlp.avg(lpvSitePower)
            pvLoadVoltage=hlp.avg(lpvLoadVoltage)
            pvSOC=hlp.avg(lpvSOC)
            if (pvPower<=30):
                pvPower=0
            pvTemp=0
            pvConsumption=pvLoadPower
            pvGeneration=pvAdjustedPower

            if (pvConsumption<0):
                pvConsumption=0

            if (pvGeneration<0):
                pvGeneration=0

            pwdate=datetime.datetime.now()
            pvDate=pwdate.strftime("%Y%m%d")
            pvTime=pwdate.strftime("%H:%M")
            pvoutz = hlp.Connection(cfg.pvo_key, cfg.pvo_systemid, cfg.pvo_host)
            if cfg.extData==True:
                pvoutz.add_status(pvDate, pvTime, power_exp=pvGeneration, power_imp=pvConsumption, temp=pvTemp, vdc=pvVoltage, battery_flow=pvBatteryFlow, load_power=pvLoadPower, soc=pvSOC, site_power=pvSitePower, load_voltage=pvLoadVoltage, ext_power_exp=pvPower)
                std_out="Date: "+str(pvDate)+" Time: " + str(pvTime) + " Generation: " + str(pvGeneration) + " Solar: " + str(pvPower) + " Load Power: " + str(pvLoadPower) + " SOC: " + str(pvSOC) + " Site Power: " + str(pvSitePower) + " Load Voltage: " + str(pvLoadVoltage) +  " Battery Flow: "+str(pvBatteryFlow)+" Temp: " + str(pvTemp) + " Solar Voltage: " + str(pvVoltage)
                logger.info(std_out)
            else:
                pvoutz.add_status(pvDate, pvTime, power_exp=pvGeneration, power_imp=pvConsumption, temp=pvTemp, vdc=pvVoltage)
                std_out="Date: "+str(pvDate)+" Time: " + str(pvTime) + " Generation: " + str(pvGeneration) + " Solar: " + str(pvPower) + " Solar Voltage: " + str(pvVoltage)
                logger.info(std_out)
        else:
            logger.info('No data sent')

    except Exception as e:
        logger.info('Main: Sleeping 5 minutes ' + str(e) )
        time.sleep(60*5)
