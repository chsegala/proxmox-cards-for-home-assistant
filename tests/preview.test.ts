// @vitest-environment happy-dom
import { expect, it } from "vitest";
import "../dev/ha-preview";

it("registers preview tags without replacing production components", () => {
  expect(customElements.get("proxmox-vm-test-card")).toBeDefined();
  expect(customElements.get("proxmox-vm-live-test-card")).toBeDefined();
  expect(customElements.get("proxmox-vm-card")).toBeUndefined();
  expect(customElements.get("proxmox-vm-card-editor")).toBeUndefined();
});
