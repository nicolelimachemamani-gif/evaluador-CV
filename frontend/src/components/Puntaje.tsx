function nivel(p: number) {
  if (p >= 75) return { texto: 'Muy buen encaje', clase: 'alto' }
  if (p >= 50) return { texto: 'Encaje parcial', clase: 'medio' }
  return { texto: 'Encaje bajo', clase: 'bajo' }
}

export default function Puntaje({ valor }: { valor: number }) {
  const radio = 52
  const circ = 2 * Math.PI * radio
  const n = nivel(valor)
  return (
    <div className={`puntaje ${n.clase}`}>
      <svg viewBox="0 0 120 120" role="img" aria-label={`Puntaje ${valor} de 100`}>
        <circle cx="60" cy="60" r={radio} className="pista" />
        <circle
          cx="60"
          cy="60"
          r={radio}
          className="avance"
          strokeDasharray={circ}
          strokeDashoffset={circ * (1 - valor / 100)}
        />
        <text x="60" y="58" textAnchor="middle" className="numero">
          {valor}
        </text>
        <text x="60" y="78" textAnchor="middle" className="de">
          de 100
        </text>
      </svg>
      <span className="nivel">{n.texto}</span>
    </div>
  )
}
