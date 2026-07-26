export interface MooringConfig {
  anchorDistance: number;

  deadweight: {
    width: number;
    length: number;
    height: number;
  };

  cable: {
    diameter: number;
    segments: number;
    sag: number;
  };
}

export const defaultMooringConfig: MooringConfig = {
  anchorDistance: 200,

  deadweight: {
    width: 5,
    length: 5,
    height: 4,
  },

  cable: {
    diameter: 0.3,
    segments: 36,
    sag: 20,
  },
};
