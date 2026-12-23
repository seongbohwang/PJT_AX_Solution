export const months = Array.from({ length: 8 }, (_, i) => `2026-0${i + 1}`)

// Production counts accepted units only. Each rejected unit has one primary defect.
export const defectTypes = ['dimension', 'surface', 'assembly', 'function']
const samples = [
  {
    name: 'BU', color: '#ea922e', opening: 420,
    product: { ko: '모터', en: 'Motor' },
    priorDemand: [175, 195, 180],
    orderChanges: [5, -5, 15, 10, 20, -5, 20, -10, 10, 20, 15, 5],
    plan: [175, 200, 200, 220, 205, 240, 225, 210],
    production: [160, 210, 175, 230, 190, 245, 205, 220],
    demand: [190, 180, 210, 200, 225, 205, 235, 210],
    defects: [[2,1,1,0], [1,1,0,1], [4,2,1,1], [1,2,1,0], [2,1,1,1], [1,0,1,0], [3,2,1,0], [1,1,0,1]],
  },
  {
    name: 'AY', color: '#4275cc', opening: 360,
    product: { ko: '제어 모듈', en: 'Control module' },
    priorDemand: [135, 145, 125],
    orderChanges: [0, 15, 10, 15, -5, 10, 0, 5, 5, 10, 15, 0],
    plan: [130, 145, 170, 130, 165, 150, 185, 155],
    production: [115, 140, 160, 125, 170, 155, 180, 150],
    demand: [130, 155, 145, 165, 150, 175, 160, 170],
    defects: [[1,1,1,0], [1,1,0,0], [2,3,1,1], [1,1,0,1], [1,2,1,0], [0,1,0,1], [1,2,1,0], [1,0,0,0]],
  },
  {
    name: 'DP', color: '#dd5964', opening: 285,
    product: { ko: '기어 키트', en: 'Gear kit' },
    priorDemand: [120, 130, 125],
    orderChanges: [5, -5, 20, 0, 5, -10, 15, 5, 10, 5, -5, -10],
    plan: [110, 140, 135, 155, 140, 145, 130, 150],
    production: [100, 145, 110, 165, 120, 150, 105, 160],
    demand: [135, 125, 155, 130, 145, 125, 165, 140],
    defects: [[2,1,0,1], [1,0,1,0], [3,1,1,1], [1,1,1,0], [2,1,1,0], [1,0,0,1], [4,1,1,1], [1,1,0,0]],
  },
  {
    name: 'ZD', color: '#68a34b', opening: 320,
    product: { ko: '모터 하우징', en: 'Motor housing' },
    priorDemand: [135, 125, 115],
    orderChanges: [-10, 20, -5, 10, -15, 10, -20, 15, -10, 5, 10, -5],
    plan: [145, 120, 155, 105, 145, 110, 120, 110],
    production: [155, 120, 145, 110, 135, 100, 125, 115],
    demand: [110, 155, 120, 145, 115, 140, 105, 150],
    defects: [[1,1,1,0], [0,1,0,0], [2,1,1,0], [1,0,1,0], [1,1,1,0], [1,0,0,0], [1,1,0,0], [0,1,0,0]],
  },
  {
    name: 'KT', color: '#229d9a', opening: 260,
    product: { ko: '회전자', en: 'Rotor' },
    priorDemand: [120, 110, 115],
    orderChanges: [0, -10, 15, 0, 20, -15, 0, 10, 5, 10, 5, -10],
    plan: [100, 125, 120, 130, 115, 120, 150, 115],
    production: [95, 130, 105, 140, 110, 125, 145, 120],
    demand: [120, 110, 135, 115, 140, 105, 125, 135],
    defects: [[1,0,1,0], [1,1,0,0], [2,1,1,1], [0,1,1,0], [1,1,0,1], [0,1,0,0], [2,1,1,0], [1,0,1,0]],
  },
]

export const divisions = samples.map(({ name, color }) => ({ name, color }))

// One sample product per division. Seed January with October–December demand.
export const productForecasts = samples.map(({ name, product, priorDemand, demand, orderChanges }) => {
  const history = [...priorDemand]
  const points = orderChanges.map((change, index) => {
    const base = Math.round(history.slice(-3).reduce((sum, value) => sum + value, 0) / 3)
    const actual = demand[index] ?? null
    history.push(actual ?? base)
    return { base, adjusted: base + change, actual }
  })
  return { name, product, points }
})

export const records = samples.flatMap((sample) => {
  let closing = sample.opening
  return months.map((month, i) => {
    const opening = closing
    const production = sample.production[i]
    const demand = sample.demand[i]
    const balance = production - demand
    closing += balance
    const defects = sample.defects[i]
    const rejected = defects.reduce((sum, n) => sum + n, 0)
    return {
      month, group: sample.name, color: sample.color, opening, production, demand, closing, balance,
      plan: sample.plan[i], defects, rejected, inspected: production + rejected,
    }
  })
})

export function sum(rows, key) {
  return rows.reduce((total, row) => total + row[key], 0)
}

export const number = (value) => value.toLocaleString('en-US')
export const signed = (value) => (value > 0 ? '+' : '') + number(value)
