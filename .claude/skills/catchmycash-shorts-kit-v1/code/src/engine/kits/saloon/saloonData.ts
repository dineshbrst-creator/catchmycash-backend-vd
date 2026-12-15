// Saloon kit layout data (no three/React) for the checkers.
/** solids for the checkers: [x0, x1, y0, y1, z0, z1, name] */
type Box = [number, number, number, number, number, number, string];
export const saloonSolids = (): Box[] => [
  [-4.1, -3.95, 0, 3.6, -10, 4, 'saloon wall W'], [3.95, 4.1, 0, 3.6, -10, 4, 'saloon wall E'], [-4, 4, 0, 0.8, -10.1, -9.45, 'back bar'], [-4, 4, 0.8, 3.6, -10.1, -9.85, 'back wall'],
  [-3.25, 3.25, 0, 0.75, -6.92, -6.08, 'bar'], [-4.1, -1.2, 0, 8.2, 3.95, 4.3, 'saloon front W'], [1.2, 4.1, 0, 8.2, 3.95, 4.3, 'saloon front E'], [-1.2, 1.2, 2.62, 8.2, 3.95, 4.3, 'saloon front top'],
  [-2.8, -2.2, 0, 0.6, -2.5, -1.9, 'table W'], [2.2, 2.8, 0, 0.6, -1.9, -1.3, 'table E'],
  [9.5, 14.5, 0, 3.2, -14.7, -14.5, 'workshop wall N'], [9.5, 9.65, 0, 3.2, -14.6, -9.4, 'workshop wall W'], [14.35, 14.5, 0, 3.2, -14.6, -9.4, 'workshop wall E'],
  [10.25, 12.55, 0, 0.92, -14.45, -13.85, 'bench'], [11.35, 12.65, 0, 0.9, -12.22, -11.58, 'work table'],
  [-14.5, -9.5, 0, 3.2, -14.7, -14.5, 'engine wall N'], [-14.5, -14.35, 0, 3.2, -14.6, -9.4, 'engine wall W'], [-9.65, -9.5, 0, 3.2, -14.6, -9.4, 'engine wall E'],
  [-14.4, -9.6, 0, 0.7, -13.95, -13.45, 'shaft'], [-14.25, -13, 0, 3.3, -14.05, -12.8, 'boiler'], [-11.95, -11.35, 0.5, 1.3, -13.85, -13.55, 'counter'],
  [-9.1, -6.1, 0, 6.5, 10.2, 12.6, 'deckhouse'], [-17, -5, -2, 0, 9, 15, 'deck'],
];
