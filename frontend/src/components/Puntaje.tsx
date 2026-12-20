function nivel(p: number) {
  if (p >= 75) return { texto: 'Muy buen encaje', clase: 'alto' }
  if (p >= 50) return { texto: 'Encaje parcial', clase: 'medio' }
  return { texto: 'Encaje bajo', clase: 'bajo' }
}

export default function Puntaje({ valor }: { valor: number }) {
  const radio = 54
  const circ = 2 * Math.PI * radio
  const n = nivel(valor)
  const valorSeguro = Math.max(0, Math.min(100, valor))

  return (
    <div className={`puntaje ${n.clase}`}>
      <div className="puntaje-anillo">
        <svg viewBox="0 0 132 132" role="img" aria-label={`Puntaje ${valorSeguro} de 100`}>
          <circle cx="66" cy="66" r={radio} className="pista" />
          <circle
            cx="66"
            cy="66"
            r={radio}
            className="avance"
            strokeDasharray={circ}
            strokeDashoffset={circ * (1 - valorSeguro / 100)}
          />
        </svg>
        <div className="puntaje-centro">
          <span className="numero">{valorSeguro}</span>
          <span className="de">de 100</span>
        </div>
      </div>
      <span className="nivel">{n.texto}</span>
    </div>
  )
}
