const BASE = import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000/api'
async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${BASE}${path}`, options)
  const data = await response.json()
  if (!response.ok) throw new Error(data.error ?? 'Request failed')
  return data as T
}
export type Dataset = {id:number;name:string;rows:number;columns:number;column_names:string[];uploaded_at:string}
export type Experiment = {id:number;dataset:number;dataset_name:string;target_column:string;algorithm:string;task:string;metrics:Record<string,number>;details?:{framework?:string;loss_history?:number[]};created_at:string}
export type AlgorithmInfo = {id:string;framework:string;available:boolean}
export type AlgorithmCatalogue = Record<'classification'|'regression',AlgorithmInfo[]>
export const getDatasets = () => request<Dataset[]>('/datasets/')
export const getAlgorithms = () => request<AlgorithmCatalogue>('/algorithms/')
export const getExperiments = () => request<Experiment[]>('/experiments/')
export const uploadDataset = (file:File) => {const form=new FormData();form.append('file',file);return request<Dataset>('/datasets/',{method:'POST',body:form})}
export const getPreview = (id:number) => request<{columns:string[];rows:Record<string,string|number>[]}>(`/datasets/${id}/preview/`)
export const trainExperiment = (data:{dataset:number;target_column:string;task:string;algorithm:string}) => request<Experiment>('/experiments/',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)})
