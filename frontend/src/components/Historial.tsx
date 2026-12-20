import type { AnalisisResumen } from '../api'
import { IconoBasura, IconoReloj } from './Iconos'

interface Props {
  items: AnalisisResumen[]
  seleccionado: number | null
  onAbrir: (id: number) => void
  onBorrar: (id: number) => void
}

const fecha = new Intl.DateTimeFormat('es-PE', { dateStyle: 'medium', timeStyle: 'short' })

function clasePuntaje(p: number): string {
  if (p >= 75) return 'alto'
  if (p >= 50) return 'medio'
  return 'bajo'
}

export default function Historial({ items, seleccionado, onAbrir, onBorrar }: Props) {
  return (
    <aside className="tarjeta historial">
      <div className="historial-cabecera">
        <h2>
          <IconoReloj width={17} height={17} />
          Historial
        </h2>
        {items.length > 0 && <span className="contador">{items.length}</span>}
      </div>

      {items.length === 0 ? (
        <div className="historial-vacio">
          <div className="icono-vacio">
            <IconoReloj width={22} height={22} />
          </div>
          <strong>Sin análisis todavía</strong>
          <p>Cada evaluación se guardará aquí para que puedas consultarla luego.</p>
        </div>
      ) : (
        <ul>
          {items.map((a) => (
            <li key={a.id} className={a.id === seleccionado ? 'activo' : ''}>
              <button type="button" className="item" onClick={() => onAbrir(a.id)}>
                <span className={`item-puntaje ${clasePuntaje(a.puntaje)}`}>{a.puntaje}</span>
                <span className="item-texto">
                  <strong title={a.puesto}>{a.puesto}</strong>
                  <small>{fecha.format(new Date(a.creado_en))}</small>
                </span>
              </button>
              <button
                type="button"
                className="borrar"
                aria-label={`Borrar análisis de ${a.puesto}`}
                title="Eliminar del historial"
                onClick={() => onBorrar(a.id)}
              >
                <IconoBasura width={15} height={15} />
              </button>
            </li>
          ))}
        </ul>
      )}
    </aside>
  )
}
