import glob,re,subprocess,sys
B=sys.argv[1:]
miss=[];n=0
for b in B:
    fs=[f for f in glob.glob(b+'-*') if re.fullmatch(re.escape(b)+r'-\d+\.(jpg|avif|webp)',f)]
    for f in fs:
        r=subprocess.run(['git','cat-file','-e','28cfed4c:'+f],capture_output=True)
        if r.returncode: miss.append(f); continue
        subprocess.run(['git','checkout','28cfed4c','--',f],check=True); n+=1
    print(b,len(fs))
print('reverted',n,'missing in 28cfed4c',miss)
