import { useCallback, useEffect, useState } from 'react'
import { analizar, borrar, listar, obtener, salud, type Analisis, type AnalisisResumen } from './api'
import Formulario from './components/Formulario'
import Historial from './components/Historial'
import Progreso from './components/Progreso'
import ResultadoVista from './components/ResultadoVista'

export default function App() {
  const [analisis, setAnalisis] = useState<Analisis | null>(null)
  const [historial, setHistorial] = useState<AnalisisResumen[]>([])
  const [cargando, setCargando] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [proveedor, setProveedor] = useState<string | null>(null)

  const refrescar = useCallback(() => {
    listar().then(setHistorial).catch(() => setHistorial([]))
  }, [])

  useEffect(() => {
    refrescar()
    salud()
      .then((s) => setProveedor(s.proveedor_ia))
      .catch(() => setProveedor(null))
  }, [refrescar])

  async function enviar(cv: File, oferta: string) {
    setCargando(true)
    setError(null)
    try {
      const nuevo = await analizar(cv, oferta)
      setAnalisis(nuevo)
      refrescar()
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Ocurrió un error inesperado.')
    } finally {
      setCargando(false)
    }
  }

  async function abrir(id: number) {
    setError(null)
    try {
      setAnalisis(await obtener(id))
    } catch (e) {
      setError(e instanceof Error ? e.message : 'No se pudo abrir el análisis.')
    }
  }

  async function eliminar(id: number) {
    await borrar(id).catch(() => undefined)
    if (analisis?.id === id) setAnalisis(null)
    refrescar()
  }

  return (
    <div className="app">
      <header className="cabecera">
        <div>
          <h1>Evaluador de CV con IA</h1>
          <p>Sube tu CV, pega la oferta y descubre qué tan bien encajas y cómo mejorar.</p>
        </div>
        {proveedor && (
          <span className={`insignia ${proveedor === 'demo' ? 'insignia-demo' : ''}`}>
            {proveedor === 'demo' ? 'Modo demo (sin IA)' : `IA: ${proveedor}`}
          </span>
        )}
      </header>

      <main className="contenido">
        <section className="columna-principal">
          <Formulario onEnviar={enviar} cargando={cargando} />
          {cargando && <Progreso />}
          {error && (
            <div className="alerta" role="alert">
              {error}
            </div>
          )}
          {analisis && !cargando && <ResultadoVista analisis={analisis} />}
        </section>
        <Historial
          items={historial}
          seleccionado={analisis?.id ?? null}
          onAbrir={abrir}
          onBorrar={eliminar}
        />
      </main>
    </div>
  )
}
