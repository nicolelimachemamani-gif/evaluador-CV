import type { AnalisisResumen } from '../api'

interface Props {
  items: AnalisisResumen[]
  seleccionado: number | null
  onAbrir: (id: number) => void
  onBorrar: (id: number) => void
}

const fecha = new Intl.DateTimeFormat('es-PE', { dateStyle: 'medium', timeStyle: 'short' })

export default function Historial({ items, seleccionado, onAbrir, onBorrar }: Props) {
  return (
    <aside className="tarjeta historial">
      <h2>Historial</h2>
      {items.length === 0 && <p className="vacio">Aún no tienes análisis.</p>}
      <ul>
        {items.map((a) => (
          <li key={a.id} className={a.id === seleccionado ? 'activo' : ''}>
            <button className="item" onClick={() => onAbrir(a.id)}>
              <span className="item-puntaje">{a.puntaje}</span>
              <span className="item-texto">
                <strong>{a.puesto}</strong>
                <small>{fecha.format(new Date(a.creado_en))}</small>
              </span>
            </button>
            <button className="borrar" aria-label="Borrar análisis" onClick={() => onBorrar(a.id)}>
              ×
            </button>
          </li>
        ))}
      </ul>
    </aside>
  )
}
