"""One-command launch of the optional portable Neo4j + Python stack."""
import os
import socket
import subprocess
import sys
import time
import threading
import webbrowser
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.local_neo4j import environment, command


def run(port=8765):
    env=environment(); os.environ.update(env)
    owned_database=None; log=None
    try:
        with socket.socket() as probe:
            present=probe.connect_ex(('127.0.0.1',7688))==0
        if not present:
            log=open(ROOT/'runtime'/'neo4j-console.log','a',encoding='utf-8')
            owned_database=subprocess.Popen(command(),env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
        from app.repository import driver
        ready=False
        for _ in range(90):
            if owned_database and owned_database.poll() is not None: break
            try:
                with driver() as db: db.verify_connectivity()
                ready=True; break
            except Exception: time.sleep(1)
        if not ready: raise RuntimeError('Neo4j indisponible. Consultez runtime/neo4j-console.log.')
        with driver() as db:
            rows,_,_=db.execute_query('MATCH (d:NereisDataset {id:$id}) RETURN count(d) AS n',id='med-v1')
        if not rows[0]['n']:
            from app.seed_neo4j import seed
            seed()
        print(f'NEREIS + Neo4j : http://127.0.0.1:{port}',flush=True)
        threading.Timer(1.5,lambda:webbrowser.open(f'http://127.0.0.1:{port}')).start()
        import uvicorn
        uvicorn.run('app.main:app',host='127.0.0.1',port=port)
    finally:
        if owned_database and owned_database.poll() is None:
            if os.name=='nt': subprocess.run(['taskkill','/PID',str(owned_database.pid),'/T','/F'],capture_output=True)
            else: owned_database.terminate()
        if log: log.close()


if __name__=='__main__': run(int(sys.argv[1]) if len(sys.argv)>1 else 8765)
