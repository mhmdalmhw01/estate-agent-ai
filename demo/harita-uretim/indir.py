"""Overture Maps açık verisinden Güngören çevresini indirir. Örnek: python indir.py buildings building height,sources (çıktı: map/building.parquet)"""
import sys,os,re,json,urllib.request,concurrent.futures as cf
import pyarrow as pa,pyarrow.parquet as pq,pyarrow.compute as pc,pyarrow.fs as fs
os.makedirs('map',exist_ok=True)
th,ty,cols=sys.argv[1],sys.argv[2],sys.argv[3].split(',')
X0,Y0,X1,Y1=28.848,41.000,28.902,41.044  # Türkiye sınırları için: 25.5,35.7,44.9,42.2 ve ülke=TR, tür=region+county süzgeci
ca=os.environ.get('SSL_CERT_FILE') or '/root/.ccr/ca-bundle.crt'
import pyarrow.fs as pf
pf.initialize_s3(pf.S3LogLevel.Error); 
s3=pf.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ.get('HTTPS_PROXY'),tls_ca_file_path=ca if os.path.exists(ca) else None)
base=f'overturemaps-us-west-2/release/2026-12-16.0/theme={th}/type={ty}'
fl=[f.path for f in s3.get_file_info(pf.FileSelector(base)) if f.path.endswith('parquet')]
def one(p):
    f=pq.ParquetFile(s3.open_input_file(p));m=f.metadata;ix={m.schema.column(i).path:i for i in range(m.num_columns)};out=[]
    for g in range(m.num_row_groups):
        r=m.row_group(g);s=lambda k:r.column(ix['bbox.'+k]).statistics
        if s('xmin').min<=X1 and s('xmax').max>=X0 and s('ymin').min<=Y1 and s('ymax').max>=Y0:
            t=f.read_row_group(g,columns=cols+['bbox','geometry']);b=t['bbox'].combine_chunks()
            k=pc.and_(pc.and_(pc.less_equal(b.field('xmin'),X1),pc.greater_equal(b.field('xmax'),X0)),pc.and_(pc.less_equal(b.field('ymin'),Y1),pc.greater_equal(b.field('ymax'),Y0)))
            out.append(t.filter(k))
    return out
print(len(fl),'dosya',flush=True)
with cf.ThreadPoolExecutor(24) as e:r=[t for o in e.map(one,fl) for t in o]
t=pa.concat_tables(r,promote_options='permissive');pq.write_table(t,f'map/{ty}.parquet');print(ty,t.num_rows)
