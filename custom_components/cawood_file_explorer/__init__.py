import shutil, base64, os, tempfile
TITLE='File Explorer'
ICON='mdi:folder'
from homeassistant.components.http import HomeAssistantView
from homeassistant.components import frontend
from homeassistant.components.http import StaticPathConfig
from aiohttp import web
from pathlib import Path
DOMAIN = __package__.split('.')[-1]
async def async_setup(hass, config):
    return True

async def async_setup_entry(hass, entry):
    state = hass.data.setdefault(DOMAIN, {})
    if not state.get('registered'):
        await hass.http.async_register_static_paths([StaticPathConfig('/'+DOMAIN+'/panel.js', str(Path(__file__).parent/'panel.js'), False)])
        hass.http.register_view(View(hass))
        state['registered'] = True
    frontend.async_register_built_in_panel(hass, 'custom', TITLE, ICON, DOMAIN, config={'_panel_custom': {'name': DOMAIN.replace('_','-'), 'module_url': '/'+DOMAIN+'/panel.js?v=0.2.0', 'embed_iframe': False}}, require_admin=True)
    state['active'] = True
    return True

async def async_unload_entry(hass, entry):
    hass.data[DOMAIN]['active'] = False
    frontend.async_remove_panel(hass, DOMAIN)
    return True

class View(HomeAssistantView):
    url = '/api/'+DOMAIN
    name = 'api:'+DOMAIN
    requires_auth = True
    def __init__(self,hass): self.hass=hass
    async def post(self, request):
        if not request['hass_user'].is_admin: raise web.HTTPForbidden()
        if not self.hass.data.get(DOMAIN, {}).get('active'): raise web.HTTPServiceUnavailable()
        try:
            data=await request.json()
            result=await self.hass.async_add_executor_job(self.run, data, request['hass_user'].id)
            return self.json(result)
        except Exception as e: return self.json({'error':str(e)}, status_code=400)
    def run(self,d,user):
        root=Path(self.hass.config.config_dir).resolve()
        def path(v):
            p=(root/v).resolve()
            if not p.is_relative_to(root): raise ValueError('Outside configuration directory')
            return p
        p=path(d.get('path','')); a=d['action']
        if a=='list': return {'items':[{'name':x.name,'dir':x.is_dir()} for x in sorted(p.iterdir(),key=lambda x:(not x.is_dir(),x.name.lower()))]}
        if a in ('read','download'):
            if p.stat().st_size>8*1024*1024: raise ValueError('8 MiB limit')
            return {'text':p.read_text() } if a=='read' else {'data':base64.b64encode(p.read_bytes()).decode()}
        if p==root: raise ValueError('Cannot modify root')
        if a in ('save','upload'):
            b=d['text'].encode() if a=='save' else base64.b64decode(d['data'],validate=True)
            if len(b)>8*1024*1024: raise ValueError('8 MiB limit')
            fd,tmp=tempfile.mkstemp(dir=p.parent)
            try:
                with os.fdopen(fd,'wb') as f: f.write(b)
                if p.exists(): os.chmod(tmp,p.stat().st_mode & 0o777)
                os.replace(tmp,p)
            finally:
                if os.path.exists(tmp): os.unlink(tmp)
        elif a=='mkdir': p.mkdir()
        elif a=='delete': p.rmdir() if p.is_dir() else p.unlink()
        elif a in ('rename','copy'):
            q=path(d['dest'])
            if q.exists(): raise ValueError('Destination exists')
            if a=='rename': p.rename(q)
            elif p.is_file(): shutil.copy2(p,q)
            else: raise ValueError('Directory copy not supported')
        else: raise ValueError('Unknown action')
        return {}
