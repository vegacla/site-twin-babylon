export interface ModuleConfig {
  cages: {
    columns: number;
    rows: number;
    width: number;
    length: number;
    depth: number;
  };

  walkways: {
    mainWidth: number;
    secondaryWidth: number;
    perimeterWidth: number;
    thickness: number;
  };
}

export const defaultModuleConfig: ModuleConfig = {
  cages: {
    columns: 2,
    rows: 6,
    width: 40,
    length: 40,
    depth: 20,
  },

  walkways: {
    mainWidth: 5,
    secondaryWidth: 2.5,
    perimeterWidth: 2.5,
    thickness: 0.45,
  },
};
