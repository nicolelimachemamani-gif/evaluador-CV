export type Prioridad = 'alta' | 'media' | 'baja'

export interface Recomendacion {
  prioridad: Prioridad
  seccion: string
  sugerencia: string
}

export interface Resultado {
  puntaje: number
  puesto: string
  resumen: string
  habilidades_coincidentes: string[]
  habilidades_faltantes: string[]
  fortalezas: string[]
  recomendaciones: Recomendacion[]
}

export interface Analisis {
  id: number
  creado_en: string
  proveedor: string
  resultado: Resultado
}

export interface AnalisisResumen {
  id: number
  creado_en: string
  puesto: string
  puntaje: number
  proveedor: string
}

async function pedir<T>(url: string, init?: RequestInit): Promise<T> {
  const r = await fetch(url, init)
  if (!r.ok) {
    let mensaje = `Error ${r.status}`
    try {
      const cuerpo = await r.json()
      if (typeof cuerpo.detail === 'string') mensaje = cuerpo.detail
    } catch {
      /* respuesta sin JSON */
    }
    throw new Error(mensaje)
  }
  return (r.status === 204 ? undefined : await r.json()) as T
}

export async function analizar(cv: File, oferta: string): Promise<Analisis> {
  const datos = new FormData()
  datos.append('cv', cv)
  datos.append('oferta', oferta)
  try {
    // El backend corta a los 120 s; este margen evita esperar para siempre.
    return await pedir('/api/analisis', {
      method: 'POST',
      body: datos,
      signal: AbortSignal.timeout(150_000),
    })
  } catch (e) {
    if (e instanceof DOMException && e.name === 'TimeoutError') {
      throw new Error('El análisis tardó demasiado. Inténtalo de nuevo en unos minutos.')
    }
    throw e
  }
}

export const listar = () => pedir<AnalisisResumen[]>('/api/analisis')
export const obtener = (id: number) => pedir<Analisis>(`/api/analisis/${id}`)
export const borrar = (id: number) => pedir<void>(`/api/analisis/${id}`, { method: 'DELETE' })
export const salud = () => pedir<{ estado: string; proveedor_ia: string }>('/api/salud')
