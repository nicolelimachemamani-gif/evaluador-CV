import { useRef, useState, type DragEvent, type FormEvent } from 'react'

interface Props {
  onEnviar: (cv: File, oferta: string) => void
  cargando: boolean
}

const MIN_OFERTA = 80

export default function Formulario({ onEnviar, cargando }: Props) {
  const [cv, setCv] = useState<File | null>(null)
  const [oferta, setOferta] = useState('')
  const [arrastrando, setArrastrando] = useState(false)
  const input = useRef<HTMLInputElement>(null)

  function elegir(archivo: File | undefined) {
    if (archivo && (archivo.type === 'application/pdf' || archivo.name.endsWith('.pdf'))) {
      setCv(archivo)
    }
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

  const faltan = Math.max(0, MIN_OFERTA - oferta.trim().length)

  return (
    <form className="tarjeta formulario" onSubmit={enviar}>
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
        onKeyDown={(e) => (e.key === 'Enter' || e.key === ' ') && input.current?.click()}
      >
        <input
          ref={input}
          type="file"
          accept="application/pdf,.pdf"
          hidden
          onChange={(e) => elegir(e.target.files?.[0])}
        />
        {cv ? (
          <>
            <strong>📄 {cv.name}</strong>
            <span>Haz clic para cambiar el archivo</span>
          </>
        ) : (
          <>
            <strong>Arrastra tu CV en PDF aquí</strong>
            <span>o haz clic para elegirlo (máx. 5 MB)</span>
          </>
        )}
      </div>

      <label className="etiqueta" htmlFor="oferta">
        Oferta de trabajo
      </label>
      <textarea
        id="oferta"
        value={oferta}
        onChange={(e) => setOferta(e.target.value)}
        placeholder="Pega aquí la descripción del puesto: título, requisitos, funciones..."
        rows={9}
      />
      <div className="pie-formulario">
        <span className="ayuda">{faltan > 0 ? `Faltan ${faltan} caracteres` : '✓ Oferta lista'}</span>
        <button type="submit" disabled={!cv || faltan > 0 || cargando}>
          {cargando ? 'Analizando…' : 'Evaluar mi CV'}
        </button>
      </div>
    </form>
  )
}
