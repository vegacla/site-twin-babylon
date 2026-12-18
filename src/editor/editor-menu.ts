import { SwitchControl } from "./switch-control";

export class EditorMenu {
  readonly element: HTMLDivElement;
  private readonly panel: HTMLDivElement;

  constructor(options: {
    showEditor: boolean;
    showToolbar: boolean;
    onShowEditorChange: (checked: boolean) => void;
    onShowToolbarChange: (checked: boolean) => void;
  }) {
    this.element = document.createElement("div");
    this.element.id = "editor-menu";

    const button = document.createElement("button");
    button.type = "button";
    button.className = "editor-menu-button";
    button.title = "Menu";
    button.setAttribute("aria-label", "Menu");
    button.innerHTML = "<span></span><span></span><span></span>";

    this.panel = document.createElement("div");
    this.panel.className = "editor-menu-panel";
    this.panel.hidden = true;

    const editorSwitch = new SwitchControl(
      "Editor",
      options.showEditor,
      options.onShowEditorChange,
    );
    const toolbarSwitch = new SwitchControl(
      "Toolbar",
      options.showToolbar,
      options.onShowToolbarChange,
    );

    this.panel.append(editorSwitch.element, toolbarSwitch.element);

    button.addEventListener("click", () => {
      this.panel.hidden = !this.panel.hidden;
    });

    this.element.append(button, this.panel);
  }

  dispose(): void {
    this.element.remove();
  }
}
