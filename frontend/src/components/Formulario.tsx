import { useRef, useState, type DragEvent, type FormEvent } from 'react'
import { IconoAlerta, IconoCheck, IconoCerrar, IconoDocumento, IconoFlecha, IconoSubir } from './Iconos'

interface Props {
  onEnviar: (cv: File, oferta: string) => void
  cargando: boolean
}

const MIN_OFERTA = 80
const MAX_PDF_BYTES = 5 * 1024 * 1024

function formatearTamano(bytes: number): string {
  if (bytes < 1024 * 1024) return `${Math.max(1, Math.round(bytes / 1024))} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

export default function Formulario({ onEnviar, cargando }: Props) {
  const [cv, setCv] = useState<File | null>(null)
  const [oferta, setOferta] = useState('')
  const [arrastrando, setArrastrando] = useState(false)
  const [avisoArchivo, setAvisoArchivo] = useState<string | null>(null)
  const input = useRef<HTMLInputElement>(null)

  function elegir(archivo: File | undefined) {
    if (!archivo) return
    const esPdf = archivo.type === 'application/pdf' || archivo.name.toLowerCase().endsWith('.pdf')
    if (!esPdf) {
      setAvisoArchivo('El archivo debe estar en formato PDF.')
      return
    }
    if (archivo.size > MAX_PDF_BYTES) {
      setAvisoArchivo('El PDF supera el límite máximo de 5 MB.')
      return
    }
    setAvisoArchivo(null)
    setCv(archivo)
  }

  function quitarArchivo() {
    setCv(null)
    setAvisoArchivo(null)
    if (input.current) input.current.value = ''
  }

  function soltar(e: DragEvent) {
    e.preventDefault()
    setArrastrando(false)
    elegir(e.dataTransfer.files[0])
  }

  function enviar(e: FormEvent) {
    e.preventDefault()
    if (cv && oferta.trim().length >= MIN_OFERTA) onEnviar(cv, oferta)
  }

  const largo = oferta.trim().length
  const faltan = Math.max(0, MIN_OFERTA - largo)
  const porcentaje = Math.min(100, Math.round((largo / MIN_OFERTA) * 100))
  const listo = Boolean(cv && faltan === 0 && !cargando)

  return (
    <form className="tarjeta formulario" onSubmit={enviar}>
      <div className="campo-bloque">
        <div className="campo-titulo">
          <span className={`campo-paso ${cv ? 'completado' : ''}`}>
            {cv ? <IconoCheck width={12} height={12} /> : '1'}
          </span>
          <span className="etiqueta-linea">Tu CV en PDF</span>
          <span className="campo-opcional">Máx. 5 MB</span>
        </div>

        <div
          className={`zona-pdf ${arrastrando ? 'activa' : ''} ${cv ? 'con-archivo' : ''}`}
          onClick={() => input.current?.click()}
          onDragOver={(e) => {
            e.preventDefault()
            setArrastrando(true)
          }}
          onDragLeave={() => setArrastrando(false)}
          onDrop={soltar}
          role="button"
          tabIndex={0}
          aria-label="Seleccionar archivo PDF del CV"
          onKeyDown={(e) => {
            if (e.key === 'Enter' || e.key === ' ') {
              e.preventDefault()
              input.current?.click()
            }
          }}
        >
          <input
            ref={input}
            type="file"
            accept="application/pdf,.pdf"
            hidden
            onChange={(e) => elegir(e.target.files?.[0])}
          />
          {cv ? (
            <div className="archivo-info">
              <div className="icono-caja icono-caja-verde">
                <IconoDocumento width={22} height={22} />
              </div>
              <div className="archivo-meta">
                <strong>{cv.name}</strong>
                <span>{formatearTamano(cv.size)} · Haz clic para reemplazar</span>
              </div>
              <button
                type="button"
                className="btn-quitar"
                aria-label="Quitar archivo"
                onClick={(e) => {
                  e.stopPropagation()
                  quitarArchivo()
                }}
              >
                <IconoCerrar width={16} height={16} />
              </button>
            </div>
          ) : (
            <>
              <div className="icono-caja">
                <IconoSubir width={22} height={22} />
              </div>
              <strong>Arrastra tu CV en PDF aquí</strong>
              <span>o haz clic para seleccionarlo desde tu equipo</span>
            </>
          )}
        </div>

        {avisoArchivo && (
          <p className="aviso-inline" role="alert">
            <IconoAlerta width={15} height={15} />
            {avisoArchivo}
          </p>
        )}
      </div>

      <div className="campo-bloque">
        <div className="campo-titulo">
          <span className={`campo-paso ${faltan === 0 ? 'completado' : ''}`}>
            {faltan === 0 ? <IconoCheck width={12} height={12} /> : '2'}
          </span>
          <label className="etiqueta-linea" htmlFor="oferta">
            Descripción de la oferta
          </label>
          <span className="campo-opcional">{largo.toLocaleString('es-PE')} caracteres</span>
        </div>

        <textarea
          id="oferta"
          value={oferta}
          onChange={(e) => setOferta(e.target.value)}
          placeholder="Pega aquí el título del puesto, requisitos técnicos, responsabilidades y habilidades deseadas..."
          rows={8}
        />

        <div className="barra-oferta" aria-hidden="true">
          <div
            className={`barra-oferta-avance ${faltan === 0 ? 'completa' : ''}`}
            style={{ width: `${porcentaje}%` }}
          />
        </div>
      </div>

      <div className="pie-formulario">
        <span className={`ayuda ${faltan === 0 ? 'ayuda-ok' : ''}`}>
          {faltan > 0 ? (
            `Faltan ${faltan} caracteres para habilitar el análisis`
          ) : (
            <>
              <IconoCheck width={15} height={15} />
              Oferta lista para evaluar
            </>
          )}
        </span>
        <button type="submit" className="btn-primario" disabled={!listo}>
          {cargando ? 'Analizando…' : 'Evaluar mi CV'}
          {!cargando && <IconoFlecha width={17} height={17} />}
        </button>
      </div>
    </form>
  )
}
