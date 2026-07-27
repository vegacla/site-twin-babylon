import {
  Camera,
  GizmoManager,
  Node,
  PointerEventTypes,
  Scene,
  TransformNode,
  Vector3,
} from "@babylonjs/core";

import type {
  LoadedAssetAssembly,
} from "../assembly/load-asset-assembly";

type EditorMode = "position" | "rotation" | "scale";

export class AssemblyEditor {
  private readonly gizmos: GizmoManager;
  private readonly rootsById = new Map<number, TransformNode>();
  private readonly rootIds = new Set<number>();
  private selected: TransformNode | null = null;
  private enabled = false;
  private mode: EditorMode = "position";
  private readonly panel: HTMLDivElement;
  private readonly selectedLabel: HTMLDivElement;
  private readonly transformText: HTMLPreElement;
  private readonly status: HTMLDivElement;
  private readonly pointerObserver;
  private readonly renderObserver;
  private lastSavedJson = "";
  private autosaveTimer: number | undefined;

  constructor(
    private readonly scene: Scene,
    private readonly assembly: LoadedAssetAssembly,
    private readonly camera: Camera,
    private readonly canvas: HTMLCanvasElement,
  ) {
    this.gizmos = new GizmoManager(scene);
    this.gizmos.usePointerToAttachGizmos = false;
    this.setGizmoMode(this.mode);

    for (const instance of assembly.instances.values()) {
      this.rootIds.add(instance.root.uniqueId);
      this.rootsById.set(
        instance.root.uniqueId,
        instance.root,
      );
    }

    this.panel = this.createPanel();
    this.selectedLabel = this.getPanelElement(
      "[data-selected]",
      HTMLDivElement,
    );
    this.transformText = this.getPanelElement(
      "[data-transform]",
      HTMLPreElement,
    );
    this.status = this.getPanelElement(
      "[data-status]",
      HTMLDivElement,
    );
    document.body.appendChild(this.panel);
    this.lastSavedJson = this.exportAssemblyJson();

    this.pointerObserver =
      scene.onPointerObservable.add((event) => {
        if (
          !this.enabled ||
          event.type !== PointerEventTypes.POINTERPICK
        ) {
          return;
        }

        const picked = event.pickInfo?.pickedMesh;
        if (!picked) return;

        this.selectNode(picked);
      });

    this.renderObserver =
      scene.onBeforeRenderObservable.add(() => {
        this.updateTransformPanel();
        this.queueAutosave();
      });
  }

  dispose(): void {
    this.scene.onBeforeRenderObservable.remove(
      this.renderObserver,
    );
    this.scene.onPointerObservable.remove(
      this.pointerObserver,
    );
    this.gizmos.dispose();
    if (this.autosaveTimer !== undefined) {
      window.clearTimeout(this.autosaveTimer);
    }
    this.panel.remove();
  }

  private createPanel(): HTMLDivElement {
    const panel = document.createElement("div");
    panel.id = "assembly-editor";
    panel.innerHTML = `
      <div class="assembly-editor-toolbar">
        <button type="button" data-action="toggle">Editor</button>
        <button type="button" data-mode="position">Mover</button>
        <button type="button" data-mode="rotation">Rotar</button>
        <button type="button" data-mode="scale">Escalar</button>
        <button type="button" data-action="copy-json">Copiar JSON</button>
        <button type="button" data-action="download-json">Descargar JSON</button>
      </div>
      <div class="assembly-editor-selected" data-selected>Sin seleccion</div>
      <pre data-transform>position: -
rotation: -
scale: -</pre>
      <div class="assembly-editor-status" data-status></div>
    `;

    panel.addEventListener("click", (event) => {
      const target = event.target;
      if (!(target instanceof HTMLElement)) return;

      if (target.dataset.action === "toggle") {
        this.setEnabled(!this.enabled);
        return;
      }

      if (target.dataset.action === "copy-json") {
        void this.copyJson();
        return;
      }

      if (target.dataset.action === "download-json") {
        this.downloadJson();
        return;
      }

      const mode = target.dataset.mode as EditorMode | undefined;
      if (mode) {
        this.mode = mode;
        this.setGizmoMode(mode);
      }
    });

    return panel;
  }

  private setEnabled(enabled: boolean): void {
    this.enabled = enabled;
    this.panel.classList.toggle("is-active", enabled);

    if (enabled) {
      if (document.pointerLockElement === this.canvas) {
        document.exitPointerLock();
      }
      this.camera.detachControl();
    } else {
      this.camera.attachControl(this.canvas, true);
    }

    if (!enabled) {
      this.selected = null;
      this.gizmos.attachToNode(null);
      this.updateTransformPanel();
    }
  }

  private setGizmoMode(mode: EditorMode): void {
    this.gizmos.positionGizmoEnabled = mode === "position";
    this.gizmos.rotationGizmoEnabled = mode === "rotation";
    this.gizmos.scaleGizmoEnabled = mode === "scale";
  }

  private selectNode(node: Node): void {
    let current: Node | null = node;

    while (current) {
      const root = this.rootsById.get(current.uniqueId);
      if (root) {
        this.selected = root;
        this.gizmos.attachToNode(root);
        this.updateTransformPanel();
        return;
      }

      if (this.rootIds.has(current.uniqueId)) {
        this.selected = current as TransformNode;
        this.gizmos.attachToNode(current);
        this.updateTransformPanel();
        return;
      }

      current = current.parent;
    }
  }

  private getPanelElement<T extends HTMLElement>(
    selector: string,
    ctor: { new(): T },
  ): T {
    const element = this.panel.querySelector(selector);

    if (!(element instanceof ctor)) {
      throw new Error(`Missing editor panel element: ${selector}`);
    }

    return element;
  }

  private updateTransformPanel(): void {
    if (!this.selected) {
      this.selectedLabel.textContent = "Sin seleccion";
      this.transformText.textContent = [
        "position m: -",
        "rotation deg: -",
        "rotation rad: -",
        "scale: -",
      ].join("\n");
      return;
    }

    const rotation =
      this.selected.rotationQuaternion?.toEulerAngles() ??
      this.selected.rotation;

    this.selectedLabel.textContent = this.selected.name;
    this.transformText.textContent = [
      `position m: ${this.formatVector(this.selected.position)}`,
      `rotation deg: ${this.formatVector(this.toDegrees(rotation))}`,
      `rotation rad: ${this.formatVector(rotation)}`,
      `scale: ${this.formatVector(this.selected.scaling)}`,
    ].join("\n");
  }

  private formatVector(vector: {
    x: number;
    y: number;
    z: number;
  }): string {
    return [
      vector.x.toFixed(3),
      vector.y.toFixed(3),
      vector.z.toFixed(3),
    ].join(", ");
  }

  private exportAssemblyJson(): string {
    const spec = structuredClone(this.assembly.spec);

    for (const instanceSpec of spec.instances) {
      const instance = this.assembly.instances.get(
        instanceSpec.id,
      );
      if (!instance) continue;

      const rotation =
        instance.root.rotationQuaternion?.toEulerAngles() ??
        instance.root.rotation;
      const localPosition =
        instance.root.position.subtract(this.assembly.origin);

      instanceSpec.position =
        this.vectorTuple(localPosition);
      instanceSpec.rotation =
        this.vectorTuple(rotation);
      instanceSpec.scale =
        this.vectorTuple(instance.root.scaling);
    }

    return `${JSON.stringify(spec, null, 2)}\n`;
  }

  private vectorTuple(vector: Vector3): [number, number, number] {
    return [
      this.round(vector.x),
      this.round(vector.y),
      this.round(vector.z),
    ];
  }

  private round(value: number): number {
    return Math.round(value * 10000) / 10000;
  }

  private toDegrees(vector: Vector3): Vector3 {
    return new Vector3(
      vector.x * 180 / Math.PI,
      vector.y * 180 / Math.PI,
      vector.z * 180 / Math.PI,
    );
  }

  private async copyJson(): Promise<void> {
    const json = this.exportAssemblyJson();

    try {
      await navigator.clipboard.writeText(json);
      this.setStatus("JSON copiado");
    } catch {
      this.setStatus("No se pudo copiar");
    }
  }

  private downloadJson(): void {
    const blob = new Blob(
      [this.exportAssemblyJson()],
      { type: "application/json" },
    );
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");

    link.href = url;
    link.download = "module-to-deadweight.json";
    link.click();
    URL.revokeObjectURL(url);
    this.setStatus("JSON descargado");
  }

  private setStatus(message: string): void {
    this.status.textContent = message;
    window.setTimeout(() => {
      if (this.status.textContent === message) {
        this.status.textContent = "";
      }
    }, 2500);
  }

  private queueAutosave(): void {
    if (!this.enabled || !this.selected) return;

    const json = this.exportAssemblyJson();
    if (json === this.lastSavedJson) return;

    if (this.autosaveTimer !== undefined) {
      window.clearTimeout(this.autosaveTimer);
    }

    this.autosaveTimer = window.setTimeout(() => {
      void this.saveJson(json);
    }, 700);
  }

  private async saveJson(json: string): Promise<void> {
    try {
      const response = await fetch("/__assembly-editor/save", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: json,
      });

      if (!response.ok) {
        throw new Error(`Save failed: ${response.status}`);
      }

      this.lastSavedJson = json;
      this.setStatus("JSON guardado");
    } catch {
      this.setStatus("No se pudo guardar");
    }
  }
}
