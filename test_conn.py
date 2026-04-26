# test_conn.py
from neo4j import GraphDatabase
uri = "bolt://localhost:7687"
auth = ("neo4j", "manal123")
try:
    drv = GraphDatabase.driver(uri, auth=auth)
    drv.verify_connectivity()
    print("CONNECTED")
except Exception as e:
    print("FAILED:", repr(e))
finally:
    try: drv.close()
    except: pass