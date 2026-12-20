import { useState } from 'react'
import type { Analisis } from '../api'
import { IconoAlerta, IconoCheck, IconoCheckCirculo, IconoCopiar, IconoEstrella, IconoLista } from './Iconos'
import Puntaje from './Puntaje'

const fechaFormato = new Intl.DateTimeFormat('es-PE', { dateStyle: 'medium', timeStyle: 'short' })

export default function ResultadoVista({ analisis }: { analisis: Analisis }) {
  const [copiado, setCopiado] = useState(false)
  const r = analisis.resultado

  const totalHabilidades = r.habilidades_coincidentes.length + r.habilidades_faltantes.length
  const cobertura = totalHabilidades > 0 ? Math.round((r.habilidades_coincidentes.length / totalHabilidades) * 100) : 0

  async function copiarResumen() {
    const lineas = [
      `Evaluación: ${r.puesto} (${r.puntaje}/100)`,
      '',
      r.resumen,
      '',
      `Habilidades coincidentes: ${r.habilidades_coincidentes.join(', ') || 'Ninguna detectada'}`,
      `Habilidades faltantes: ${r.habilidades_faltantes.join(', ') || 'Ninguna'}`,
      '',
      'Recomendaciones:',
      ...r.recomendaciones.map((rec) => `- [${rec.prioridad.toUpperCase()}] ${rec.seccion}: ${rec.sugerencia}`),
    ]
    try {
      await navigator.clipboard.writeText(lineas.join('\n'))
      setCopiado(true)
      setTimeout(() => setCopiado(false), 2000)
    } catch {
      /* portapapeles no disponible */
    }
  }

  return (
    <article className="tarjeta resultado">
      <div className="resultado-cabecera">
        <Puntaje valor={r.puntaje} />
        <div className="resultado-info">
          <div className="resultado-meta">
            <span className="meta-pill">Motor: {analisis.proveedor}</span>
            <span className="meta-fecha">{fechaFormato.format(new Date(analisis.creado_en))}</span>
            <button type="button" className="btn-secundario" onClick={copiarResumen}>
              {copiado ? <IconoCheck width={14} height={14} /> : <IconoCopiar width={14} height={14} />}
              {copiado ? 'Copiado' : 'Copiar resumen'}
            </button>
          </div>
          <h2>{r.puesto}</h2>
          <p className="resumen">{r.resumen}</p>
        </div>
      </div>

      {totalHabilidades > 0 && (
        <div className="cobertura">
          <div className="cobertura-texto">
            <span>Cobertura de habilidades detectadas</span>
            <strong>
              {r.habilidades_coincidentes.length} de {totalHabilidades} ({cobertura}%)
            </strong>
          </div>
          <div className="cobertura-barra" aria-hidden="true">
            <div className="cobertura-relleno" style={{ width: `${cobertura}%` }} />
          </div>
        </div>
      )}

      <div className="rejilla">
        <section className="panel-habilidades panel-ok">
          <div className="seccion-cabecera">
            <h3>
              <IconoCheckCirculo width={17} height={17} className="icono-verde" />
              Lo que ya tienes
            </h3>
            <span className="contador contador-verde">{r.habilidades_coincidentes.length}</span>
          </div>
          <ul className="chips">
            {r.habilidades_coincidentes.map((h) => (
              <li key={h} className="chip chip-ok">
                {h}
              </li>
            ))}
            {r.habilidades_coincidentes.length === 0 && <li className="vacio">Ninguna detectada</li>}
          </ul>
        </section>

        <section className="panel-habilidades panel-falta">
          <div className="seccion-cabecera">
            <h3>
              <IconoAlerta width={17} height={17} className="icono-ambar" />
              Lo que te falta
            </h3>
            <span className="contador contador-ambar">{r.habilidades_faltantes.length}</span>
          </div>
          <ul className="chips">
            {r.habilidades_faltantes.map((h) => (
              <li key={h} className="chip chip-falta">
                {h}
              </li>
            ))}
            {r.habilidades_faltantes.length === 0 && (
              <li className="vacio">Cubres todas las habilidades detectadas.</li>
            )}
          </ul>
        </section>
      </div>

      {r.fortalezas.length > 0 && (
        <section className="bloque-seccion">
          <div className="seccion-cabecera">
            <h3>
              <IconoEstrella width={17} height={17} className="icono-azul" />
              Fortalezas destacadas
            </h3>
          </div>
          <ul className="lista-fortalezas">
            {r.fortalezas.map((f) => (
              <li key={f}>
                <span className="fortaleza-icono" aria-hidden="true">
                  <IconoCheck width={13} height={13} />
                </span>
                <span>{f}</span>
              </li>
            ))}
          </ul>
        </section>
      )}

      <section className="bloque-seccion">
        <div className="seccion-cabecera">
          <h3>
            <IconoLista width={17} height={17} className="icono-azul" />
            Recomendaciones para tu CV
          </h3>
          <span className="contador">{r.recomendaciones.length}</span>
        </div>
        <ol className="recomendaciones">
          {r.recomendaciones.map((rec, i) => (
            <li key={i} className={`rec-item rec-${rec.prioridad}`}>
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
