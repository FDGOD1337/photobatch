import argparse,csv
from pathlib import Path
from PIL import Image,ImageOps

def process(source,out,size=1000,padding=80):
    if not 0<=padding<size/2 or size>8000: raise ValueError('Неверные размеры')
    source=Path(source);out=Path(out);out.mkdir(parents=True,exist_ok=True)
    if source.resolve()==out.resolve(): raise ValueError('Выберите отдельную папку')
    images=sorted(p for p in source.iterdir() if p.is_file() and p.suffix.lower() in ('.png','.jpg','.jpeg','.webp'))
    names=[p.stem+'.png' for p in images]
    if len({n.casefold() for n in names})!=len(names) or any((out/n).exists() for n in names) or (out/'report.csv').exists(): raise FileExistsError('Конфликт выходных имён')
    rows=[]
    for p,name in zip(images,names):
        try:
            with Image.open(p) as raw:
                im=ImageOps.exif_transpose(raw).convert('RGBA');orig=im.size
                im.thumbnail((size-2*padding,size-2*padding),Image.Resampling.LANCZOS)
                canvas=Image.new('RGB',(size,size),'white');canvas.paste(im,((size-im.width)//2,(size-im.height)//2),im);canvas.save(out/name,'PNG')
                rows.append([p.name,name,str(orig),str(im.size),'ok'])
        except (OSError,ValueError) as e: rows.append([p.name,'','','',str(e)])
    with (out/'report.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['source','output','original','content','status']);w.writerows(rows)
    return rows
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('output');p.add_argument('--size',type=int,default=1000);p.add_argument('--padding',type=int,default=80);a=p.parse_args();print(process(a.source,a.output,a.size,a.padding))
