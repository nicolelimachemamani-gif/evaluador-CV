import { useEffect, useState } from 'react'
import { IconoCheck } from './Iconos'

const PASOS = [
  { desde: 0, texto: 'Leyendo y extrayendo el texto de tu CV' },
  { desde: 3, texto: 'Comparando tu experiencia con los requisitos' },
  { desde: 12, texto: 'Redactando fortalezas y recomendaciones' },
  { desde: 30, texto: 'Alta demanda en el modelo, seguimos intentando' },
  { desde: 70, texto: 'Probando con un modelo de respaldo' },
]

export default function Progreso() {
  const [segundos, setSegundos] = useState(0)

  useEffect(() => {
    const inicio = Date.now()
    const id = setInterval(() => setSegundos(Math.floor((Date.now() - inicio) / 1000)), 500)
    return () => clearInterval(id)
  }, [])

  const indiceActivo = Math.max(
    0,
    PASOS.reduce((acc, p, idx) => (segundos >= p.desde ? idx : acc), 0),
  )
  const visibles = PASOS.slice(0, Math.max(3, indiceActivo + 1))

  return (
    <div className="tarjeta progreso" role="status" aria-live="polite">
      <div className="progreso-cabecera">
        <div className="progreso-titulo">
          <div className="spinner" aria-hidden="true" />
          <div>
            <strong>Analizando tu CV</strong>
            <span>Suele tardar entre 10 y 40 segundos (máx. 2 min)</span>
          </div>
        </div>
        <span className="tiempo-badge">{segundos} s</span>
      </div>

      <div className="barra-progreso" aria-hidden="true">
        <div className="barra-progreso-shimmer" />
      </div>

      <ul className="pasos-progreso">
        {visibles.map((p, i) => {
          const estado = i < indiceActivo ? 'hecho' : i === indiceActivo ? 'activo' : 'pendiente'
          return (
            <li key={p.desde} className={estado}>
              <span className="paso-indicador" aria-hidden="true">
                {estado === 'hecho' ? <IconoCheck width={12} height={12} /> : null}
              </span>
              {p.texto}
            </li>
          )
        })}
      </ul>
    </div>
  )
}
