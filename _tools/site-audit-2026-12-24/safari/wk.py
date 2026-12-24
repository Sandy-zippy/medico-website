import os,subprocess,time
from selenium import webdriver
from selenium.webdriver.webkitgtk.options import Options
from selenium.webdriver.webkitgtk.service import Service
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1'
def start(k,w=390,h=844,ua=True):
    d=90+k
    subprocess.Popen(['Xvfb',f':{d}','-screen','0','1500x1000x24','-nolisten','tcp'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1.2)
    env={**os.environ,'DISPLAY':f':{d}','LIBGL_ALWAYS_SOFTWARE':'1','WEBKIT_DISABLE_SANDBOX_THIS_IS_DANGEROUS':'1','NO_AT_BRIDGE':'1'}
    o=Options(); o.binary_location='/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1/MiniBrowser'
    o.add_argument('--automation'); 
    if ua: o.add_argument('--user-agent='+UA)
    o.add_argument('--autoplay-policy=allow-without-sound') if False else None
    s=Service('/usr/bin/WebKitWebDriver',port=4500+k,env=env)
    dr=webdriver.WebKitGTK(options=o,service=s); dr.set_window_size(w,h); return dr
