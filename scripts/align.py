import zipfile,struct,sys,os
src,dst=sys.argv[1],sys.argv[2]
zin=zipfile.ZipFile(src)
ALIGN=4
def align_extra(extra, off_extra_needed):
    # find local extra header start alignment: data_off = 30 + len(name) + len(extra)
    # we will pad extra with 0xD935 header
    return extra
out=open(dst,'wb')
cd_index=bytearray()
with open(src,'rb'):
    pass
for info in zin.infolist():
    name=info.filename.encode('utf-8')
    data=zin.read(info.filename)
    if info.compress_type==zipfile.ZIP_DEFLATED:
        import zlib
        comp=zlib.compressobj(9,zlib.DEFLATED,-15); cdata=comp.compress(data)+comp.flush(); crc=zlib.crc32(data)&0xffffffff; csize=len(cdata); usize=len(data)
        method=8
    else:
        cdata=data; crc=zlib.crc32(data)&0xffffffff; csize=usize=len(data); method=0
    extra=info.extra or b''
    # store extra in local header
    local_head=30+len(name)
    # need data start aligned if method==0 and name start aligned
    header_extra=extra
    if method==0:
        # current file offset:
        off=out.tell()
        # data start = off + 30 + len(name) + len(header_extra)
        cur=off+local_head+len(header_extra)
        pad=(ALIGN-(cur%ALIGN))%ALIGN
        if pad:
            if pad<4: pad+=ALIGN
            header_extra=header_extra+struct.pack('<HH',0xD935,pad-4)+b'\x00'*(pad-4)
    lh=struct.pack('<IHHHHHIIIHH',0x04034b50,info.extract_version,0,method,info.date_time[3]*32+info.date_time[4],info.date_time[0],crc,csize,usize,len(name),len(header_extra))
    offset=out.tell()
    out.write(lh); out.write(name); out.write(header_extra); out.write(cdata)
    # central directory entry
    cd_extra=extra
    # external_attr default
    ext=info.external_attr if info.external_attr else 0o600<<16
    cd=struct.pack('<IHHHHHHIIIHHHHHII',0x02014b50,(info.create_version or 20),info.extract_version,0,method,info.date_time[3]*32+info.date_time[4],info.date_time[0],crc,csize,usize,len(name),len(cd_extra),0,0,0,ext,offset)
    cd_index+=cd+name+cd_extra
cd_off=out.tell()
out.write(cd_index)
out.write(struct.pack('<IHHHHIIH',0x06054b50,0,0,len(zin.namelist()),len(zin.namelist()),len(cd_index),cd_off,0))
out.close()
zi=zipfile.ZipFile(dst)
print("verify:",zi.testzip())
# check resource.arsc alignment
raw=open(dst,'rb').read()
z2=zipfile.ZipFile(dst)
for i in z2.infolist():
    if i.filename=='resources.arsc':
        name=i.filename.encode()
        off=0
        # find local header offset via central directory
        for c in z2.infolist(): pass
        break
import struct as st
# locate local header for resources.arsc
pos=0
while True:
    pos=raw.find(b'PK\x03\x04',pos)
    if pos<0: break
    nlen,csize=st.unpack_from('<HH',raw,pos+26)
    nm=raw[pos+30:pos+30+nlen].decode('utf-8','replace')
    if nm=='resources.arsc':
        data_off=pos+30+nlen+st.unpack_from('<H',raw,pos+28)[0]
        print('resources.arsc local offset',pos,'data offset',data_off,'align%4=',data_off%4)
        break
    pos+=4
