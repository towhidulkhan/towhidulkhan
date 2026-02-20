###Fetch Data from zkteco Biometric Access Machine and save in MSSQL DB

def get_attendance(dev_name, ip_add, port, password): #timeout=100, force_udp=False, ommit_ping=False):
    #from pyzk import ZK, const
    from zk import ZK, const
    import pymssql
    #import datetime
    from datetime import datetime
    import time
    import sys

    device_id = dev_name
    device_ip = ip_add
    device_port = port
    device_password = password
    conn = None   
    zk = ZK(device_ip, device_port, password=0, timeout=100, force_udp=False, ommit_ping=False) 
    try:
        conn = zk.connect()
           
        if conn:
            server = '<db_host>'
            database = '<db_name>'
            username = '<db_user>'
            password = '<db_pass>'
            conn_mssql = pymssql.connect(server=server, user=username, password=password, database=database)
            cursor = conn_mssql.cursor()
            #print(device_id)    

        ##while True:
        ##conn.disable_device()
        attendance = zk.get_attendance()
        #current_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        #cursor.execute("select top 1 Timestamp from Persons where DeviceID like {device_id} order by Timestamp desc")
        #query = """select top 1 Timestamp from Persons where DeviceID like ? order by Timestamp desc"""
        #cursor.execute(query, device_id)
        #cursor.execute("select top 1 Timestamp from Persons where=%s order by Timestamp desc")
        #last_date_tmp = cursor.fetchall() 
        cursor.execute("select top 1 Timestamp from Persons where DeviceID = '%s' order by Timestamp desc"%device_id)
        last_date = cursor.fetchmany(1)
        #last_date = datetime.strptime(last_date_tmp, "%Y-%m-%d %H:%M:%S")
        #print (last_date)
        conn_mssql.commit()
        for record in attendance:
            user_id = record.user_id
            timestamp = record.timestamp
            status = record.status
            #print (timestamp)
            if (timestamp > last_date[0][0]) or (not last_date[0][0]):
            #if timestamp > last_date[0][0]:
                cursor.execute("INSERT INTO Persons (DeviceID, UserID, Timestamp, Status) VALUES (%s, %s, %s, %s)",(device_id, user_id, timestamp, status))
                conn_mssql.commit()
                #print (timestamp)
                with open('data.log', 'a') as file:
                        file.write(f"UserID: {user_id}")
                        file.write(f"  Timestamp: {timestamp}")
                        file.write(f"  Status: {status}\n")
                        #break
                    #conn.enable_device()
                    #print(attendance)
                    ### print(user_id, timestamp, status)
        ##time.sleep(30)

        if conn:
                conn.disconnect()
                cursor.close()
                conn_mssql.close()
    except:
        print("Exception Triggered")
        return True

#def run():
get_attendance('PAS4250800777','192.168.11.161', port=4370, password=0)  #timeout=100, force_udp=False, ommit_ping=False)    
get_attendance('CQUE232260065','103.126.217.234', port=4370, password=0)  #timeout=100, force_udp=False, ommit_ping=False)    

