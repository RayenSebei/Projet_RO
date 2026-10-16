"""Optional portable Neo4j runtime, bound to loopback and isolated to this project.

The downloaded distribution is not included in the source archive. No system
service is installed. A random local password is stored in ignored runtime/.
"""
import json
import os
import secrets
import subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
RUNTIME=ROOT/'runtime'
DIST=RUNTIME/'neo4j-community-2026.09.0'
SETTINGS=RUNTIME/'local-settings.json'


def configuration():
    if not DIST.exists():
        raise RuntimeError('Distribution Neo4j portable absente. Utilisez Docker Compose ou une base existante.')
    if SETTINGS.exists(): return json.loads(SETTINGS.read_text(encoding='utf-8'))
    candidates=list((RUNTIME/'java').glob('jdk-*')) if (RUNTIME/'java').exists() else []
    if os.environ.get('JAVA_HOME'): candidates.append(Path(os.environ['JAVA_HOME']))
    for root in [Path(os.environ.get('ProgramFiles','C:/Program Files'))/'JetBrains',Path(os.environ.get('ProgramFiles','C:/Program Files'))/'Android']:
        if root.exists(): candidates.extend(root.glob('*/jbr'))
    java=None
    for candidate in candidates:
        binary=candidate/'bin'/'java.exe'
        if binary.exists():
            r=subprocess.run([str(binary),'-version'],capture_output=True,text=True)
            if any(f'version "{v}.' in r.stderr for v in (21,25)): java=candidate; break
    if not java: raise RuntimeError('Java 21 ou 25 est requis pour Neo4j portable.')
    settings=dict(java_home=str(java),NEO4J_URI='bolt://127.0.0.1:7688',NEO4J_USER='neo4j',NEO4J_PASSWORD=secrets.token_urlsafe(24),NEO4J_DATABASE='neo4j')
    config=DIST/'conf'/'neo4j.conf'
    text=config.read_text(encoding='utf-8')
    overrides={'server.default_listen_address':'127.0.0.1','server.default_advertised_address':'127.0.0.1','server.bolt.listen_address':'127.0.0.1:7688','server.bolt.advertised_address':'127.0.0.1:7688','server.http.listen_address':'127.0.0.1:7475','server.http.advertised_address':'127.0.0.1:7475','server.memory.heap.initial_size':'256m','server.memory.heap.max_size':'512m','server.memory.pagecache.size':'256m','dbms.usage_report.enabled':'false'}
    # JetBrains' bundled runtime omits the optional incubator vector module.
    # This research graph does not use vector indexes.
    text='\n'.join(line for line in text.splitlines() if line.partition('=')[0].strip() not in overrides and 'jdk.incubator.vector' not in line)
    text+='\n'+'\n'.join(f'{k}={v}' for k,v in overrides.items())+'\n'
    config.write_text(text,encoding='utf-8')
    env={**os.environ,'JAVA_HOME':str(java),'NEO4J_HOME':str(DIST)}
    r=subprocess.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(DIST/'bin'/'neo4j-admin.ps1'),'dbms','set-initial-password',settings['NEO4J_PASSWORD']],env=env,capture_output=True,text=True)
    if r.returncode: raise RuntimeError('Initialisation Neo4j impossible : '+(r.stdout+r.stderr).replace(settings['NEO4J_PASSWORD'],'[REDACTED]')[-1800:])
    SETTINGS.write_text(json.dumps(settings,indent=2),encoding='utf-8')
    return settings


def environment():
    settings=configuration()
    return {**os.environ,**{k:v for k,v in settings.items() if k.startswith('NEO4J_')},'JAVA_HOME':settings['java_home'],'NEO4J_HOME':str(DIST),'NEREIS_DATA_SOURCE':'neo4j'}


def command():
    return ['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(DIST/'bin'/'neo4j.ps1'),'console']

if __name__=='__main__':
    env=environment()
    print('Neo4j portable : Bolt 127.0.0.1:7688, Browser 127.0.0.1:7475. Identifiants locaux initialises.',flush=True)
    raise SystemExit(subprocess.call(command(),env=env))
