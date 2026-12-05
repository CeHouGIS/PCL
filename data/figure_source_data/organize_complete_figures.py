from pathlib import Path
import csv,json,math,zipfile,subprocess,os,collections,bisect,shutil,hashlib
from xml.sax.saxutils import escape
INPUT=Path(__file__).resolve().parent
B=Path(os.environ.get('PCL_ROOT',str(INPUT.parent.parent if (INPUT/'source_tables').exists() else INPUT.parent)))
O=Path(os.environ.get('PCL_OUTPUT',str(B/'exports/Previous_figures_complete')));O.mkdir(parents=True,exist_ok=True)
R=INPUT/'source_tables' if (INPUT/'source_tables').exists() else B/'data/results'
CODE=INPUT/'plotting_code' if (INPUT/'plotting_code').exists() else B/'code'
checks=[];index=[]
def read(path):
 with open(R/path,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def table(rows):return [list(rows[0])]+[list(r.values()) for r in rows] if rows else [['status'],['No available rows']]
def col(j):
 s=''
 while j:j,a=divmod(j-1,26);s=chr(65+a)+s
 return s
def workbook(path,sheets):
 ns='http://schemas.openxmlformats.org/spreadsheetml/2006/main';rel='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
  z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'+''.join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' for i in range(1,len(sheets)+1))+'</Types>')
  z.writestr('_rels/.rels',f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="{rel}/officeDocument" Target="xl/workbook.xml"/></Relationships>')
  z.writestr('xl/workbook.xml',f'<workbook xmlns="{ns}" xmlns:r="{rel}"><sheets>'+''.join(f'<sheet name="{escape(n)}" sheetId="{i}" r:id="rId{i}"/>' for i,n in enumerate(sheets,1))+'</sheets></workbook>')
  z.writestr('xl/_rels/workbook.xml.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+''.join(f'<Relationship Id="rId{i}" Type="{rel}/worksheet" Target="worksheets/sheet{i}.xml"/>' for i in range(1,len(sheets)+1))+'</Relationships>')
  for i,(name,rows) in enumerate(sheets.items(),1):
   with z.open(f'xl/worksheets/sheet{i}.xml','w') as f:
    f.write(f'<worksheet xmlns="{ns}"><sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews><sheetData>'.encode())
    for rn,row in enumerate(rows,1):
     cells=[]
     for cn,v in enumerate(row,1):
      v=str(v);coord=f'{col(cn)}{rn}';num=False
      if not v:continue
      if rn>1:
       try:num=math.isfinite(float(v))
       except ValueError:pass
      cells.append(f'<c r="{coord}"><v>{v}</v></c>' if num else f'<c r="{coord}" t="inlineStr"><is><t xml:space="preserve">{escape(v)}</t></is></c>')
     f.write((f'<row r="{rn}">'+''.join(cells)+'</row>').encode())
    f.write(f'</sheetData><autoFilter ref="A1:{col(len(rows[0]))}{len(rows)}"/></worksheet>'.encode())
 # Verify XML cell values and row count, not just ZIP integrity.
 import xml.etree.ElementTree as E
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None
  for i,(name,rows) in enumerate(sheets.items(),1):
   n=0
   with z.open(f'xl/worksheets/sheet{i}.xml') as f:
    for _,r in E.iterparse(f,events=['end']):
     if r.tag!=f'{{{ns}}}row':continue
     actual={c.attrib['r']:''.join(c.itertext()) for c in r}
     expected={f'{col(j)}{n+1}':str(v) for j,v in enumerate(rows[n],1) if str(v)}
     assert actual==expected,(path,name,n);n+=1;r.clear()
   assert n==len(rows)
 checks.append({'file':path.name,'sheets':{n:len(r)-1 for n,r in sheets.items()},'readback':'pass'})
def export(stem,title,sheets,note,script,status='Complete plotting data'):
 folder=O/stem;folder.mkdir(exist_ok=True)
 about=[['Item','Notes'],['Figure',stem],['Content',title],['Status',status],['Source script',script],['Notes',note],['Data source','Restored GitHub result tables; no data from Fig1.xlsx. Models were not refitted. The K1000 cultural permutation test was recomputed using the original function.']]
 sheets={'Notes':about,**sheets}
 workbook(folder/(stem+'.xlsx'),sheets)
 for name,rows in sheets.items():
  with open(folder/(name+'.csv'),'w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
 index.append({'figure':stem,'title':title,'status':status,'workbook':stem+'/'+stem+'.xlsx','note':note})
ci=read('cultural_validation/city_pair_ci.csv');mapping=read('cultural_validation/city_country_mapping.csv');mp={r['city']:r for r in mapping}
assert len(ci)==25155 and len(mp)==130
lookup={(r['k'],tuple(sorted((r['city_1'],r['city_2'])))):r for r in ci};assert len(lookup)==len(ci)
analysis=read('cultural_validation/analysis_dataset_all_pairs.csv')
cult={k:[r for r in analysis if r['k']==k and r['same_country']=='0' and all(r[c] not in ('','nan') for c in ('ci_symmetric','cultdist','dist'))] for k in ('200','500','1000')}
validation=json.loads((R/'cultural_validation/validation_results.json').read_text())
def flatten(x,prefix=''):
 out=[]
 if isinstance(x,dict):
  for k,v in x.items():out+=flatten(v,prefix+'.'+k if prefix else k)
 else:out.append([prefix,json.dumps(x,ensure_ascii=False)])
 return out
export('ci_vs_cultural_distance_nature','Cultural distance versus CI (three K values)',{**{p:table(cult[k]) for p,k in zip('abc',cult)},'original_statistics':[['key','value']]+flatten(validation)},'a=K200, b=K500, c=K1000. Original cross-country and missing-value filters are preserved. The x variable is cultdist and the y variable is ci_symmetric. Out-of-range observations are retained; use the axis limits in the original script.','code/cultural_validation/plot_nature_style.py')
export('ci_vs_cultural_distance_nature_k1000','Cultural distance versus CI (K1000)',{'a':table(cult['1000'])},'Uses the same observations as panel c of the three-K figure. The two-sided Spearman country-label permutation P value was recomputed using the original function; see cultural_test_results.csv in the package root.','code/k1000_validation_figures/plot_k1000_validation.py')
pairs=read('morphology_concordance_validation/moco_morphology_similarity_pairs.csv');morph={}
for k in cult:
 morph[k]=[{**r,'k':k,'ci_symmetric':lookup[(k,tuple(sorted((r['city_1'],r['city_2']))))]['ci_symmetric']} for r in pairs]
 assert len(morph[k])==8385
mstats=read('morphology_concordance_validation/morphology_concordance_results.csv')
export('morphology_similarity_vs_ci','Morphology similarity versus CI (three K values)',{**{p:table(morph[k]) for p,k in zip('abc',cult)},'group_statistics':table(read('morphology_concordance_validation/morphology_similarity_quintiles.csv')),'test_results':table(mstats)},'a=K200, b=K500, c=K1000. primary_similarity_quintile contains the original quintile labels; ci_symmetric is the y variable. All MoCo similarity fields and original groups are retained. Whiskers follow the 5th/95th percentile rule.','code/morphology_concordance_validation/plot_morphology_concordance.py')
geo=[];breaks=[1000,2500,5000,7500,10000,15000];labels=['<1000','1000–2500','2500–5000','5000–7500','7500–10000','10000–15000','>=15000']
for r in ci:
 if r['k']!='1000':continue
 a,b=mp[r['city_1']],mp[r['city_2']];la,lb=map(math.radians,(float(a['latitude']),float(b['latitude'])));dl=math.radians(float(a['longitude'])-float(b['longitude']))
 h=math.sin((la-lb)/2)**2+math.cos(la)*math.cos(lb)*math.sin(dl/2)**2;d=2*6371.0088*math.asin(math.sqrt(min(1,max(0,h))));g=bisect.bisect_right(breaks,d)
 geo.append({**r,'distance_km':repr(d),'distance_group':g+1,'distance_label_km':labels[g],'same_country':int(a['iso3']==b['iso3'])})
# Cross-check reconstructed distances against independent saved morphology pair table.
md={tuple(sorted((r['city_1'],r['city_2']))):float(r['distance_km']) for r in pairs}
err=max(abs(float(r['distance_km'])-md[tuple(sorted((r['city_1'],r['city_2'])))]) for r in geo);assert err<1e-7
checks.append({'geographic_distance_max_abs_difference_km':err})
def quant(v,q):
 i=(len(v)-1)*q;l=int(i);return v[l]+(v[min(l+1,len(v)-1)]-v[l])*(i-l)
def boxes(rows,group):
 groups=collections.defaultdict(list)
 for r in rows:groups[r[group]].append(float(r['ci_symmetric']))
 result=[]
 for g,v in sorted(groups.items()):
  v.sort();lo=quant(v,.05);hi=quant(v,.95);q1=quant(v,.25);q3=quant(v,.75)
  lw=min(x for x in v if x>=lo);uw=max(x for x in v if x<=hi)
  result.append({'group':g,'n':len(v),'median':quant(v,.5),'q1':q1,'q3':q3,'p05':lo,'p95':hi,'lower_whisker':min(lw,q1),'upper_whisker':max(uw,q3)})
 return result
export('ci_vs_geographic_distance_nature','Geographic distance groups versus CI (K1000)',{'a':table(geo),'a_boxplot_statistics':table(boxes(geo,'distance_group')),'test_results':table(read('geographic_baseline_validation/geographic_baseline_results.csv'))},'Great-circle distances are calculated from city coordinates using the original Earth radius of 6371.0088 km and divided into seven groups. These are not the CEPII country distances used in the cultural analysis. Whiskers are the outermost observations within the 5th/95th percentile bounds.','code/geographic_baseline_validation/plot_geographic_baseline.py')
activation=read('global_ci_activation/city_ci_activation_summary.csv');acc=collections.defaultdict(list)
for r in ci:
 for city in (r['city_1'],r['city_2']):acc[(r['k'],city)].append(float(r['ci_symmetric']))
byk=[{'k':k,'city':c,'n_partners':len(v),'mean_ci':sum(v)/len(v)} for (k,c),v in sorted(acc.items())];assert all(r['n_partners']==129 for r in byk)
for r in activation:
 val=sum(sum(acc[(k,r['city'])])/129 for k in cult)/3;assert abs(val-float(r['mean_ci_activation']))<1e-12
export('global_ci_activation_map','Global city CI activation map',{'a':table(activation),'city_means_by_K':table(byk)},'Panel a contains the 130 city points and their coordinates. mean_ci_activation is the mean symmetric CI across all three K values, verified against the city-pair data. Basemap boundary files are not included.','code/global_ci_activation/plot_global_ci_activation.py')
fe=[r for r in read('dyadic_dependence_validation/shared_city_fixed_effects_results.csv') if r['k']=='1000' and r['model'] in ('source_city','target_city','source_and_target_city')]
control=[r for r in read('dyadic_dependence_validation/city_label_permutation_regression_results.csv') if r['k']=='1000' and r['predictor']=='historical_connection']
diag=read('dyadic_dependence_validation/dependence_diagnostics_results.csv')
# Recover historical pair labels using the exact original matching rules.
import pandas as pd, importlib.util
from openpyxl import load_workbook

def module_at(name,path):
 spec=importlib.util.spec_from_file_location(name,str(path));module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
hist=INPUT/'input_workbooks/historical_city_connection_layers_138x138.xlsx'
if not hist.exists():hist=B/'data/raw/historical_city_connection_layers_138x138.xlsx'
matcher=module_at('historical_match',CODE/'direct_tie_layer_validation/calculate_direct_tie_correlation.py')
cl=pd.read_excel(hist,sheet_name='City List');normalized={matcher.normalize(c):c for c in mp}
hmap={r.city:matcher.ALIASES.get(r.city,normalized.get(matcher.normalize(r.city))) for r in cl.itertuples()};hmap={a:b for a,b in hmap.items() if b}
assert len(hmap)==130 and len(set(hmap.values()))==130
rev={b:a for a,b in hmap.items()};countries={hmap[r.city]:r.country for r in cl.itertuples() if r.city in hmap}
historical={k:[] for k in cult}
dm=pd.read_excel(hist,sheet_name='Direct Tie Matrix',index_col=0);sm=pd.read_excel(hist,sheet_name='Shared Regime Matrix',index_col=0)
for r in ci:
 a,b=rev[r['city_1']],rev[r['city_2']]
 assert int(dm.loc[a,b])==int(dm.loc[b,a]) and int(sm.loc[a,b])==int(sm.loc[b,a])
 historical[r['k']].append({**r,'historical_city_1':a,'historical_city_2':b,'country_1':countries[r['city_1']],'country_2':countries[r['city_2']],'same_country':int(countries[r['city_1']]==countries[r['city_2']]),'direct_tie':int(dm.loc[a,b]),'shared_regime':int(sm.loc[a,b])})
direct=read('direct_tie_layer_validation/direct_tie_correlation_results.csv');regime=read('shared_regime_validation/shared_regime_correlation_results.csv')
for field,stats in [('direct_tie',direct),('shared_regime',regime)]:
 for r in stats:
  records=historical[r['k']];pos=[float(t['ci_symmetric']) for t in records if t[field]];neg=[float(t['ci_symmetric']) for t in records if not t[field]]
  assert len(pos)==int(r['n_'+field+'_pairs']);assert abs(sum(pos)/len(pos)-float(r['mean_ci_'+field]))<1e-12;assert abs(sum(neg)/len(neg)-float(r['mean_ci_no_'+field]))<1e-12
  checks.append({'k':r['k'],'group':field,'n_positive':len(pos),'means_match_original':True})
for stem,title,stats,field,script in [('direct_tie_vs_ci','Direct historical ties versus CI',direct,'direct_tie','direct_tie_layer_validation/plot_direct_tie.py'),('shared_regime_vs_ci','Shared historical regime versus CI',regime,'shared_regime','shared_regime_validation/plot_shared_regime.py')]:
 export(stem,title,{**{p:table(historical[k]) for p,k in zip('abc',cult)},**{p+'_boxplot_statistics':table(boxes(historical[k],field)) for p,k in zip('abc',cult)},'test_results':table(stats)},'a=K200, b=K500, c=K1000. '+field+' is the original binary group label; ci_symmetric is the y variable. City-pair counts and both group means match the saved results.','code/'+script)
# Fix the diagnostic country grouping from the historical workbook, not ISO codes.
hlookup={tuple(sorted((r['city_1'],r['city_2']))):r for r in historical['1000']}
dyad=[]
for r in geo:
 h=hlookup[tuple(sorted((r['city_1'],r['city_2'])))];dyad.append({**r,'same_country_iso':r['same_country'],'same_country':h['same_country'],'country_1':h['country_1'],'country_2':h['country_2'],'direct_tie':h['direct_tie'],'shared_regime':h['shared_regime']})
row=next(r for r in diag if r['k']=='1000');assert sum(r['same_country'] for r in dyad)==int(row['n_same_country_pairs'])==182
for key,flag in [('mean_ci_same_country',1),('mean_ci_cross_country',0)]:
 v=[float(r['ci_symmetric']) for r in dyad if r['same_country']==flag];assert abs(sum(v)/len(v)-float(row[key]))<1e-12
index[:]=[r for r in index if r['figure']!='dyadic_dependence_diagnostics_k1000']
folder=O/'dyadic_dependence_diagnostics_k1000'
for f in folder.glob('*.csv'):f.unlink()
checks[:]=[r for r in checks if r.get('file')!='dyadic_dependence_diagnostics_k1000.xlsx' and 'same_country_mapping_pairs' not in r]
export('dyadic_dependence_diagnostics_k1000','Dyadic dependence diagnostics',{'a':table(dyad),'a_boxplot_statistics':table(boxes(dyad,'distance_group')),'b':table(dyad),'b_boxplot_statistics':table(boxes(dyad,'same_country')),'c':table(fe),'d':table(control),'diagnostic_statistics':table(diag)},'a=geographic distance; b=same-country versus cross-country pairs using country names from the historical workbook (182 same-country pairs); c=city fixed-effect R-squared; d=historical-tie coefficients after adjustment for controls. Panels a/b contain observations; c/d contain plotted bar values and saved test results. same_country_iso is an auxiliary audit field only.','code/dyadic_dependence_validation/plot_dyadic_dependence_validation.py')
# Reconstruct five interaction layers on a copy, preserving the original download.
inputs=O/'input_workbooks';inputs.mkdir(exist_ok=True);shutil.copy2(hist,inputs/hist.name)
builder=module_at('five_type_builder',CODE/'five_type_interaction_validation/build_five_type_layers.py');builder.WORKBOOK=inputs/'historical_five_type_derived.xlsx';shutil.copy2(hist,builder.WORKBOOK);builder.main()
pt=pd.read_excel(builder.WORKBOOK,sheet_name='Interaction Pairs').fillna('');five=[]
for r in pt.to_dict('records'):
 a,b=hmap.get(r['city_a']),hmap.get(r['city_b'])
 if a is None or b is None:continue
 five.append({**r,'city_1':a,'city_2':b,'k':'1000','ci_symmetric':lookup[('1000',tuple(sorted((a,b))))]['ci_symmetric']})
fstats=read('five_type_interaction_validation/five_type_ci_summary.csv')
for r in fstats:
 v=sorted(float(x['ci_symmetric']) for x in five if x['category_code']==r['category_code']);assert len(v)==int(r['n_city_pairs'])
 for key,value in [('mean_ci',sum(v)/len(v)),('median_ci',quant(v,.5)),('q25_ci',quant(v,.25)),('q75_ci',quant(v,.75))]:assert abs(value-float(r[key]))<1e-12,(r['category_code'],key)
 checks.append({'category':r['category_code'],'n':len(v),'mean_median_quartiles_match':True})
export('five_interaction_types_vs_ci','Five historical interaction types versus CI',{'a':table(five),'a_boxplot_statistics':table(boxes(five,'category_code')),'original_group_statistics':table(fstats)},'K1000. Rebuilt from source evidence using the original build_five_type_layers.py. A city pair may belong to multiple categories. Evidence, city pairs and CI are retained. Counts, means, medians and quartiles for all five groups match the saved results.','code/five_type_interaction_validation/plot_five_type_ci.py')
export('combined_validation_k1000','Two-panel validation (K1000)',{'a':table(historical['1000']),'a_boxplot_statistics':table(boxes(historical['1000'],'direct_tie')),'b':table(morph['1000']),'b_boxplot_statistics':table(boxes(morph['1000'],'primary_similarity_quintile')),'a_test_results':table([r for r in direct if r['k']=='1000']),'b_test_results':table([r for r in mstats if r['k']=='1000'])},'a=direct historical ties, grouped by direct_tie; b=morphology similarity, grouped by primary_similarity_quintile.','code/k1000_validation_figures/plot_k1000_validation.py')
export('combined_cultural_direct_morphology_k1000','Three-panel validation (K1000)',{'a':table(cult['1000']),'b':table(historical['1000']),'b_boxplot_statistics':table(boxes(historical['1000'],'direct_tie')),'c':table(morph['1000']),'c_boxplot_statistics':table(boxes(morph['1000'],'primary_similarity_quintile'))},'a=cultural distance, b=direct historical ties, c=morphology similarity. Observation-level data are complete for all panels. See cultural_test_results.csv for the two-sided cultural permutation test.','code/k1000_validation_figures/plot_k1000_validation.py')
# The script also defines a four-panel figure, so supply its source data separately.
export('combined_external_validation_k1000','Four-panel validation (script-defined; original image not tracked)',{'a':table(cult['1000']),'b':table(historical['1000']),'c':table(historical['1000']),'d':table(morph['1000'])},'a=cultural distance, b=direct historical ties, c=shared historical regimes, d=morphology similarity. This four-panel figure is defined by the existing script, but its original rendered image is not tracked in Git. It is not presented as a recovered original image.','code/k1000_validation_figures/plot_k1000_validation.py')
# Recompute the exact two-sided country-label Spearman annotation used by K1000.
import ast,numpy as np
from scipy import stats
source=ast.parse((CODE/'k1000_validation_figures/plot_k1000_validation.py').read_text())
node=next(n for n in source.body if isinstance(n,ast.FunctionDef) and n.name=='cultural_spearman_permutation')
env={'np':np,'stats':stats};exec(compile(ast.Module(body=[node],type_ignores=[]),'original_permutation_function','exec'),env)
cf=pd.DataFrame(cult['1000']);cf['cultdist']=pd.to_numeric(cf['cultdist']);cf['ci_symmetric']=pd.to_numeric(cf['ci_symmetric'])
rho,pvalue=env['cultural_spearman_permutation'](cf)
with open(O/'cultural_test_results.csv','w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows([['k','n_pairs','spearman_rho','two_sided_country_label_permutation_p','attempted_permutations','seed'],[1000,len(cf),rho,pvalue,9999,20260803]])
checks.append({'cultural_k1000_spearman_rho':rho,'country_permutation_p_two_sided':pvalue})
# Preserve a unified pair audit table across all K values.
allhistorical=[r for k in cult for r in historical[k]]
with open(O/'historical_city_pair_data_all_K.csv','w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(table(allhistorical))
with open(O/'historical_city_mapping.csv','w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows([['historical_city','ci_city','historical_country']]+[[a,b,countries[b]] for a,b in hmap.items()])

# Restore original PNG/PDF figures from git blobs and include them beside their data.
restored=0
for record in index:
 stem=record['figure']
 for suffix in ('.png','.pdf'):
  candidates=list((B/'images').glob('*/'+stem+suffix)) if (B/'images').exists() else []
  candidates.append(INPUT/stem/(stem+suffix))
  for p in candidates:
   if p.is_file():shutil.copy2(p,O/stem/p.name);restored+=1;break
workbook(O/'00_figure_data_index.xlsx',{'figure_index':table(index)})
with open(O/'00_figure_data_index.csv','w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(table(index))
# Retain source tables and scripts with provenance, enabling trace-back independent of this workspace.
raw=O/'source_tables';raw.mkdir(exist_ok=True)
for p in R.glob('*/*'):
 if p.is_file() and p.suffix in ('.csv','.json'):
  dest=raw/p.parent.name/p.name;dest.parent.mkdir(exist_ok=True);shutil.copy2(p,dest)
shutil.copytree(CODE,O/'plotting_code',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
shutil.copy2(__file__,O/Path(__file__).name)
(O/'validation_results.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2))
(O/'Notes.txt').write_text('Complete source-data package for historical figures\n\nFig1.xlsx was used only as a formatting reference; none of its data are included. The package contains complete panel data for 11 saved figures and one additional script-defined four-panel figure. Each figure has an Excel workbook with a/b/c/d panel sheets, CSV files and statistics. PNG/PDF files are copies of the original Git-tracked figures, not newly rendered figures.\n\nThe historical workbook is in input_workbooks. Its Chinese definition text has been translated into English; numerical values, city names and group labels are unchanged. Five interaction layers were generated on a copy using the original rules. There are 1848 direct-tie pairs, 1880 shared-regime pairs, and 1814/13/23/1809/43 pairs in the five interaction categories. The diagnostic historical-country grouping has 182 same-country pairs. Counts, means and quartiles were checked against saved results. Historical country labels differ from ISO labels; the diagnostic figure follows the original historical labels.\n\nBoxplots use the original 5th/95th percentile whisker rule. source_tables contains saved result tables; plotting_code contains original plotting code. Regression panels c/d provide saved bar values and test results, not newly refitted models. The K1000 two-sided country-label cultural permutation test was recomputed with the original function, seed 20260803 and 9999 permutations. See cultural_test_results.csv; test definitions differ between figure versions.\n\nTo rebuild, install openpyxl, numpy, pandas and scipy, set PCL_ROOT to the project path and PCL_OUTPUT to a new output directory, and run organize_complete_figures.py. The published package preferentially uses its bundled source_tables and plotting_code.\n',encoding='utf-8')
manifest=[]
for p in sorted(O.rglob('*')):
 if p.is_file():manifest.append({'file':str(p.relative_to(O)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(O/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
with zipfile.ZipFile(O.with_suffix('.zip'),'w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(O.rglob('*')):
  if p.is_file():z.write(p,str(p.relative_to(O.parent)))
print(json.dumps({'figures':len(index),'restored_images':restored,'zip_mb':O.with_suffix('.zip').stat().st_size/1024**2,'cultural_counts':{k:len(v) for k,v in cult.items()},'checks':len(checks)},ensure_ascii=False))
