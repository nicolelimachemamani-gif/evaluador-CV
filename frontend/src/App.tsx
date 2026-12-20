import { useCallback, useEffect, useState } from 'react'
import { analizar, borrar, listar, obtener, salud, type Analisis, type AnalisisResumen } from './api'
import Formulario from './components/Formulario'
import Historial from './components/Historial'
import { IconoAlerta, IconoMarca } from './components/Iconos'
import Progreso from './components/Progreso'
import ResultadoVista from './components/ResultadoVista'

function nombreProveedor(proveedor: string): string {
  if (proveedor === 'gemini') return 'Gemini'
  if (proveedor === 'claude') return 'Claude'
  if (proveedor === 'demo') return 'Modo demo'
  return proveedor
}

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
    <div className="pagina">
      <div className="app">
        <header className="cabecera">
          <div className="marca">
            <IconoMarca className="marca-icono" />
            <div>
              <h1>Evaluador de CV con IA</h1>
              <p>Compara tu CV con una oferta laboral y obtén un plan claro de mejora.</p>
            </div>
          </div>
          {proveedor && (
            <span className={`insignia ${proveedor === 'demo' ? 'insignia-demo' : 'insignia-ia'}`}>
              <span className="punto" aria-hidden="true" />
              {proveedor === 'demo' ? 'Modo demo (sin IA)' : `Motor: ${nombreProveedor(proveedor)}`}
            </span>
          )}
        </header>

        <ol className="guia-pasos" aria-label="Cómo funciona">
          <li>
            <span className="paso-num">1</span>
            Sube tu CV en PDF
          </li>
          <li className="paso-sep" aria-hidden="true" />
          <li>
            <span className="paso-num">2</span>
            Pega la oferta de trabajo
          </li>
          <li className="paso-sep" aria-hidden="true" />
          <li>
            <span className="paso-num">3</span>
            Revisa tu puntaje y recomendaciones
          </li>
        </ol>

        <main className="contenido">
          <section className="columna-principal">
            <Formulario onEnviar={enviar} cargando={cargando} />
            {cargando && <Progreso />}
            {error && (
              <div className="alerta" role="alert">
                <IconoAlerta className="alerta-icono" />
                <span>{error}</span>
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

        <footer className="pie-app">
          <span>Los análisis se guardan en tu historial local de esta instancia.</span>
          <a href="/docs" target="_blank" rel="noreferrer">
            Documentación de la API
          </a>
        </footer>
      </div>
    </div>
  )
}
