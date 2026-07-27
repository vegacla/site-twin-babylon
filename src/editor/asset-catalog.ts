export interface EditorAsset {
  id: string;
  label: string;
  url: string;
  thumbnail?: string;
}

const assetIds = [
  "boya",
  "boya-cilindrica-acero",
  "boya-cilindrica-acero-5000l",
  "boya-cilindrica-acero-7000l",
  "cabo",
  "cabo-15m-doble-guardacabo",
  "cabo-amarra",
  "cabo-con-guardacabo",
  "cadena-mallete",
  "contrapeso-boya",
  "destorcedor",
  "eslabon-mallete",
  "flotador",
  "grillete",
  "grillete-maestro",
  "guardacabo",
  "linea-principal",
  "muerto-ancla",
  "oreja-cercha",
  "pata-boya",
  "pata-gallo",
  "placa-fondeo",
  "ponton",
  "pulguera",
];

export const editorAssets: EditorAsset[] = assetIds.map(
  (id) => ({
    id,
    label: id.replaceAll("-", " "),
    url: `/assets/${id}/${id}.glb`,
    thumbnail: `/assets/${id}/${id}-render.png`,
  }),
);
