import { useEffect, useState } from 'react'

const PASOS = [
  { desde: 0, texto: 'Leyendo tu CV…' },
  { desde: 3, texto: 'Comparando tu experiencia con la oferta…' },
  { desde: 12, texto: 'Redactando recomendaciones…' },
  { desde: 30, texto: 'La IA está con mucha demanda, seguimos intentando…' },
  { desde: 70, texto: 'Ya casi, probando con otro modelo de IA…' },
]

export default function Progreso() {
  const [segundos, setSegundos] = useState(0)

  useEffect(() => {
    const inicio = Date.now()
    const id = setInterval(() => setSegundos(Math.floor((Date.now() - inicio) / 1000)), 500)
    return () => clearInterval(id)
  }, [])

  const paso = [...PASOS].reverse().find((p) => segundos >= p.desde) ?? PASOS[0]

  return (
    <div className="tarjeta progreso" role="status" aria-live="polite">
      <div className="spinner" aria-hidden="true" />
      <div>
        <strong>{paso.texto}</strong>
        <span>
          {segundos} s · Suele tardar entre 10 y 40 segundos (máx. 2 min)
        </span>
      </div>
    </div>
  )
}
