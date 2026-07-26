import {
  UniversalCamera,
  Vector3,
} from "@babylonjs/core";

import type { ModuleLayout } from "../module/module-layout";

const FAST_CAMERA_SPEED = 2.4;
const FINE_CAMERA_SPEED = 0.35;
const FAST_VERTICAL_SPEED = 12;
const FINE_VERTICAL_SPEED = 1.75;

interface VerticalInput {
  up: boolean;
  down: boolean;
}

export class CameraController {
  readonly camera: UniversalCamera;

  private readonly verticalInput: VerticalInput = {
    up: false,
    down: false,
  };

  private fineMovement = false;

  private readonly handleKeyDown: (
    e: KeyboardEvent,
  ) => void;

  private readonly handleKeyUp: (
    e: KeyboardEvent,
  ) => void;

  private readonly handleBlur: () => void;

  constructor(
    private readonly canvas: HTMLCanvasElement,
    scene: import("@babylonjs/core").Scene,
    layout: ModuleLayout,
  ) {
    this.camera = new UniversalCamera(
      "player-camera",
      new Vector3(0, 5, layout.minZ - 20),
      scene,
    );

    this.camera.setTarget(
      new Vector3(0, 2, layout.minZ + 50),
    );

    this.camera.attachControl(canvas, true);

    this.camera.speed = FAST_CAMERA_SPEED;
    this.camera.inertia = 0.65;
    this.camera.angularSensibility = 2200;
    this.camera.minZ = 0.05;
    this.camera.maxZ = 2000;
    this.camera.fov = 1.15;

    this.camera.applyGravity = false;
    this.camera.checkCollisions = true;

    this.camera.ellipsoid = new Vector3(
      0.45,
      0.9,
      0.45,
    );

    this.camera.ellipsoidOffset = new Vector3(
      0,
      0.9,
      0,
    );

    this.camera.keysUp.push(87);
    this.camera.keysDown.push(83);
    this.camera.keysLeft.push(65);
    this.camera.keysRight.push(68);

    canvas.addEventListener("click", () => {
      if (
        document.pointerLockElement !== canvas
      ) {
        void canvas.requestPointerLock();
      }
    });

    this.handleKeyDown = (event: KeyboardEvent) => {
      if (
        event.code === "AltLeft" ||
        event.code === "AltRight"
      ) {
        this.setFineMovement(true);
        event.preventDefault();
      }

      if (event.code === "Space") {
        this.verticalInput.up = true;
        event.preventDefault();
      }

      if (
        event.code === "ShiftLeft" ||
        event.code === "ShiftRight"
      ) {
        this.verticalInput.down = true;
      }
    };

    this.handleKeyUp = (event: KeyboardEvent) => {
      if (
        event.code === "AltLeft" ||
        event.code === "AltRight"
      ) {
        this.setFineMovement(false);
        event.preventDefault();
      }

      if (event.code === "Space") {
        this.verticalInput.up = false;
      }

      if (
        event.code === "ShiftLeft" ||
        event.code === "ShiftRight"
      ) {
        this.verticalInput.down = false;
      }
    };

    this.handleBlur = () => {
      this.setFineMovement(false);
    };

    window.addEventListener(
      "keydown",
      this.handleKeyDown,
    );

    window.addEventListener(
      "keyup",
      this.handleKeyUp,
    );

    window.addEventListener("blur", this.handleBlur);
  }

  update(deltaSeconds: number): void {
    const verticalSpeed = this.fineMovement
      ? FINE_VERTICAL_SPEED
      : FAST_VERTICAL_SPEED;

    if (this.verticalInput.up) {
      this.camera.cameraDirection.y +=
        verticalSpeed * deltaSeconds;
    }

    if (this.verticalInput.down) {
      this.camera.cameraDirection.y -=
        verticalSpeed * deltaSeconds;
    }
  }

  private setFineMovement(enabled: boolean): void {
    this.fineMovement = enabled;
    this.camera.speed = enabled
      ? FINE_CAMERA_SPEED
      : FAST_CAMERA_SPEED;
  }

  dispose(): void {
    window.removeEventListener(
      "keydown",
      this.handleKeyDown,
    );

    window.removeEventListener(
      "keyup",
      this.handleKeyUp,
    );

    window.removeEventListener(
      "blur",
      this.handleBlur,
    );

    this.camera.dispose();
  }
}
