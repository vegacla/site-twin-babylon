export class SwitchControl {
  readonly element: HTMLLabelElement;
  private readonly input: HTMLInputElement;

  constructor(
    label: string,
    checked: boolean,
    onChange: (checked: boolean) => void,
  ) {
    this.element = document.createElement("label");
    this.element.className = "switch-control";

    this.input = document.createElement("input");
    this.input.type = "checkbox";
    this.input.checked = checked;

    const track = document.createElement("span");
    track.className = "switch-control-track";

    const text = document.createElement("span");
    text.className = "switch-control-label";
    text.textContent = label;

    this.input.addEventListener("change", () => {
      onChange(this.input.checked);
    });

    this.element.append(this.input, track, text);
  }
}
