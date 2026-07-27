import {
  GizmoManager,
  Node,
  PointerEventTypes,
  Scene,
  TransformNode,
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
  private readonly pointerObserver;

  constructor(
    private readonly scene: Scene,
    assembly: LoadedAssetAssembly,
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
    document.body.appendChild(this.panel);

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
  }

  dispose(): void {
    this.scene.onPointerObservable.remove(
      this.pointerObserver,
    );
    this.gizmos.dispose();
    this.panel.remove();
  }

  private createPanel(): HTMLDivElement {
    const panel = document.createElement("div");
    panel.id = "assembly-editor";
    panel.innerHTML = `
      <button type="button" data-action="toggle">Editor</button>
      <button type="button" data-mode="position">Mover</button>
      <button type="button" data-mode="rotation">Rotar</button>
      <button type="button" data-mode="scale">Escalar</button>
    `;

    panel.addEventListener("click", (event) => {
      const target = event.target;
      if (!(target instanceof HTMLElement)) return;

      if (target.dataset.action === "toggle") {
        this.setEnabled(!this.enabled);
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

    if (!enabled) {
      this.selected = null;
      this.gizmos.attachToNode(null);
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
        return;
      }

      if (this.rootIds.has(current.uniqueId)) {
        this.selected = current as TransformNode;
        this.gizmos.attachToNode(current);
        return;
      }

      current = current.parent;
    }
  }
}
