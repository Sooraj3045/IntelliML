import { useEffect, useState } from 'react'
import { Activity, ArrowUpRight, BrainCircuit, Database, FileUp, FlaskConical, RefreshCw, Sparkles } from 'lucide-react'
import { AlgorithmCatalogue, Dataset, Experiment, getAlgorithms, getDatasets, getExperiments, getPreview, trainExperiment, uploadDataset } from './api'

const title = (s:string) => s.replaceAll('_',' ').replace(/\b\w/g,c=>c.toUpperCase())

export default function App() {
  const [datasets,setDatasets]=useState<Dataset[]>([])
  const [experiments,setExperiments]=useState<Experiment[]>([])
  const [selected,setSelected]=useState<number|''>('')
  const [target,setTarget]=useState('')
  const [task,setTask]=useState('classification')
  const [algorithm,setAlgorithm]=useState('random_forest')
  const [preview,setPreview]=useState<{columns:string[];rows:Record<string,string|number>[]} | null>(null)
  const [catalogue,setCatalogue]=useState<AlgorithmCatalogue|null>(null)
  const [busy,setBusy]=useState(false)
  const [message,setMessage]=useState('')
  const [error,setError]=useState('')
  const active=datasets.find(d=>d.id===selected)
  const fallback={classification:['logistic_regression','random_forest','decision_tree'],regression:['linear_regression','random_forest','decision_tree']}
  const algorithms=catalogue?catalogue[task as 'classification'|'regression']:fallback[task as 'classification'|'regression'].map(id=>({id,framework:'scikit-learn',available:true}))
  const label=(a:{id:string;framework:string;available:boolean})=>`${title(a.id).replace(/\bMlp\b/,'MLP')} · ${a.framework}${a.available?'':' (not installed)'}`

  async function refresh(){
    try {const [d,e]=await Promise.all([getDatasets(),getExperiments()]);setDatasets(d);setExperiments(e);if(!selected&&d.length)setSelected(d[0].id)}
    catch(err){setError(err instanceof Error?err.message:'Cannot connect to backend')}
  }
  useEffect(()=>{void refresh();getAlgorithms().then(setCatalogue).catch(()=>setCatalogue(null))},[])
  useEffect(()=>{if(!active){setPreview(null);setTarget('');return}setTarget(active.column_names.at(-1)??'');getPreview(active.id).then(setPreview).catch(e=>setError(e.message))},[selected,datasets.length])
  async function upload(file?:File){
    if(!file)return;setBusy(true);setError('');setMessage('')
    try{const d=await uploadDataset(file);await refresh();setSelected(d.id);setMessage(`Uploaded ${d.name}`)}
    catch(e){setError(e instanceof Error?e.message:'Upload failed')}finally{setBusy(false)}
  }
  async function train(){
    if(!selected||!target){setError('Select a dataset and target column.');return}
    setBusy(true);setError('');setMessage('')
    try{const e=await trainExperiment({dataset:Number(selected),target_column:target,task,algorithm});setExperiments(old=>[e,...old]);setMessage('Training completed and experiment saved.')}
    catch(e){setError(e instanceof Error?e.message:'Training failed')}finally{setBusy(false)}
  }
  const scores=experiments.map(e=>e.metrics.accuracy??e.metrics.r2).filter((n):n is number=>typeof n==='number')
  const avg=scores.length?`${Math.round(scores.reduce((a,b)=>a+b,0)/scores.length*100)}%`:'—'

  return <div className="shell">
    <aside className="sidebar"><div className="brand"><div className="logo"><BrainCircuit/></div><div><b>IntelliML</b><small>ML WORKSPACE</small></div></div><p className="nav-label">WORKSPACE</p><div className="nav active"><Activity size={17}/> Overview</div><div className="nav"><Database size={17}/> Datasets <span>{datasets.length}</span></div><div className="nav"><FlaskConical size={17}/> Experiments <span>{experiments.length}</span></div><div className="side-foot"><i/> API workspace <span>Local</span></div></aside>
    <main><header><div><small className="eyebrow">MACHINE LEARNING PLATFORM</small><h1>Overview</h1></div><button className="refresh" onClick={()=>void refresh()}><RefreshCw size={17}/></button></header>
      <section className="hero"><div><div className="tag"><Sparkles size={14}/> YOUR ML WORKSPACE</div><h2>Turn your data into<br/><em>intelligence.</em></h2><p>Upload a dataset, train a model, and evaluate its performance — all in one place.</p></div><div className="hero-mark"><BrainCircuit size={100}/><span>DATA → MODEL → INSIGHT</span></div></section>
      <section className="stats"><Stat icon={<Database/>} label="DATASETS" value={String(datasets.length).padStart(2,'0')} note="Uploaded to workspace"/><Stat icon={<FlaskConical/>} label="EXPERIMENTS" value={String(experiments.length).padStart(2,'0')} note="Training runs completed"/><Stat icon={<Activity/>} label="AVG. SCORE" value={avg} note="Accuracy or R² where available"/><Stat icon={<BrainCircuit/>} label="PLATFORM" value="READY" note="Local development mode"/></section>
      <section className="columns"><div className="panel"><PanelHead kicker="01 / DATA INPUT" title="Dataset library" count={`${datasets.length} FILES`}/><label className="drop"><input type="file" accept=".csv,text/csv" onChange={e=>void upload(e.target.files?.[0])}/><FileUp size={23}/><b>Upload your CSV dataset</b><span>CSV only · Maximum 10 MB</span><small>Click here to browse files</small></label>{datasets.length?datasets.map(d=><button key={d.id} className={`dataset ${selected===d.id?'chosen':''}`} onClick={()=>setSelected(d.id)}><strong>CSV</strong><span><b>{d.name}</b><small>{d.rows} rows · {d.columns} columns</small></span><ArrowUpRight size={15}/></button>):<p className="empty">Your uploaded datasets will appear here.</p>}</div>
      <div className="panel"><PanelHead kicker="02 / MODEL TRAINING" title="Train an experiment"/><Field label="DATASET"><select value={selected} onChange={e=>setSelected(Number(e.target.value)||'')}><option value="">Select a dataset</option>{datasets.map(d=><option key={d.id} value={d.id}>{d.name}</option>)}</select></Field><Field label="TARGET COLUMN"><select value={target} onChange={e=>setTarget(e.target.value)} disabled={!active}><option value="">Choose target</option>{(active?.column_names??[]).map(c=><option key={c}>{c}</option>)}</select></Field><div className="twins"><Field label="TASK TYPE"><select value={task} onChange={e=>{setTask(e.target.value);setAlgorithm('random_forest')}}><option value="classification">Classification</option><option value="regression">Regression</option></select></Field><Field label="ALGORITHM"><select value={algorithm} onChange={e=>setAlgorithm(e.target.value)}>{algorithms.map(a=><option key={a.id} value={a.id} disabled={!a.available}>{label(a)}</option>)}</select></Field></div><button className="primary" disabled={busy||!selected} onClick={()=>void train()}><BrainCircuit size={17}/>{busy?'Working…':'Train model'}<ArrowUpRight size={16}/></button><p className="hint">80/20 train-test split with automatic numeric and categorical preprocessing. Neural networks (PyTorch, TensorFlow) train for 40 epochs and may take a little longer.</p></div></section>
      {preview&&<section className="panel"><PanelHead kicker="03 / DATA EXPLORER" title="Dataset preview" count="FIRST 8 ROWS"/><div className="table-wrap"><table><thead><tr>{preview.columns.map(c=><th key={c}>{c}</th>)}</tr></thead><tbody>{preview.rows.map((r,i)=><tr key={i}>{preview.columns.map(c=><td key={c}>{String(r[c]??'')}</td>)}</tr>)}</tbody></table></div></section>}
      <section className="panel"><PanelHead kicker="04 / MODEL EVALUATION" title="Recent experiments"/>{experiments.length?experiments.map(e=><div className="run" key={e.id}><div className="run-icon"><FlaskConical/></div><div className="run-info"><b>{title(e.algorithm).replace(/\bMlp\b/,'MLP')}</b><small>{e.details?.framework?`${e.details.framework} · `:''}{e.dataset_name} · {title(e.task)} · target: {e.target_column}</small></div><div className="metrics">{Object.entries(e.metrics).filter(([k])=>k!=='test_samples').map(([k,v])=><span key={k}>{title(k)} <b>{v.toFixed(3)}</b></span>)}</div></div>):<p className="empty">No experiments yet. Upload a CSV and train your first model.</p>}</section>
      {message&&<div className="notice good">{message}</div>}{error&&<div className="notice bad">{error}<button onClick={()=>setError('')}>Dismiss</button></div>}
      <footer>INTELLIML · BUILT FOR EXPERIMENTATION <span>LOCAL DEVELOPMENT BUILD</span></footer>
    </main>
  </div>
}
function Stat({icon,label,value,note}:{icon:React.ReactNode;label:string;value:string;note:string}){return <div className="stat"><div>{icon}<small>{label}</small></div><b>{value}</b><span>{note}</span></div>}
function PanelHead({kicker,title,count}:{kicker:string;title:string;count?:string}){return <div className="panel-head"><div><small>{kicker}</small><h3>{title}</h3></div>{count&&<label>{count}</label>}</div>}
function Field({label,children}:{label:string;children:React.ReactNode}){return <label className="field"><small>{label}</small>{children}</label>}
