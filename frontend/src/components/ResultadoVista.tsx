import type { Analisis } from '../api'
import Puntaje from './Puntaje'

export default function ResultadoVista({ analisis }: { analisis: Analisis }) {
  const r = analisis.resultado
  return (
    <article className="tarjeta resultado">
      <div className="resultado-cabecera">
        <Puntaje valor={r.puntaje} />
        <div>
          <h2>{r.puesto}</h2>
          <p className="resumen">{r.resumen}</p>
        </div>
      </div>

      <div className="rejilla">
        <section>
          <h3>✅ Lo que ya tienes</h3>
          <ul className="chips">
            {r.habilidades_coincidentes.map((h) => (
              <li key={h} className="chip chip-ok">
                {h}
              </li>
            ))}
            {r.habilidades_coincidentes.length === 0 && <li className="vacio">Ninguna detectada</li>}
          </ul>
        </section>
        <section>
          <h3>⚠️ Lo que te falta</h3>
          <ul className="chips">
            {r.habilidades_faltantes.map((h) => (
              <li key={h} className="chip chip-falta">
                {h}
              </li>
            ))}
            {r.habilidades_faltantes.length === 0 && <li className="vacio">¡Nada! Cubres todo</li>}
          </ul>
        </section>
      </div>

      {r.fortalezas.length > 0 && (
        <section>
          <h3>💪 Fortalezas</h3>
          <ul className="lista">
            {r.fortalezas.map((f) => (
              <li key={f}>{f}</li>
            ))}
          </ul>
        </section>
      )}

      <section>
        <h3>📝 Recomendaciones para tu CV</h3>
        <ol className="recomendaciones">
          {r.recomendaciones.map((rec, i) => (
            <li key={i}>
              <span className={`prioridad p-${rec.prioridad}`}>{rec.prioridad}</span>
              <div>
                <strong>{rec.seccion}</strong>
                <p>{rec.sugerencia}</p>
              </div>
            </li>
          ))}
        </ol>
      </section>
    </article>
  )
}
