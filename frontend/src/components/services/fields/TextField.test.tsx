import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, it, expect, vi } from "vitest";
import { TextField } from "@/components/services/fields/TextField";

const baseProps = {
  id: "name",
  label: "Название",
  value: "",
  onChange: () => {},
  placeholder: "Стрижка",
};

describe("TextField", () => {
  it("связывает label с input", () => {
    render(<TextField {...baseProps} />);
    expect(screen.getByLabelText("Название")).toBeInTheDocument();
  });

  it("показывает переданное value", () => {
    render(<TextField {...baseProps} value="Маникюр" />);
    expect(screen.getByLabelText("Название")).toHaveValue("Маникюр");
  });

  it("вызывает onChange с введённой строкой", async () => {
    const user = userEvent.setup();
    const onChange = vi.fn();
    render(<TextField {...baseProps} onChange={onChange} />);

    await user.type(screen.getByLabelText("Название"), "a");

    expect(onChange).toHaveBeenCalledWith("a");
  });

  it("поле необязательное, если required не передан", () => {
    render(<TextField {...baseProps} />);
    expect(screen.getByLabelText("Название")).not.toBeRequired();
  });

  it("помечает input как required, когда required=true", () => {
    render(<TextField {...baseProps} required />);
    expect(screen.getByLabelText("Название")).toBeRequired();
  });

  it("показывает placeholder", () => {
    render(<TextField {...baseProps} placeholder="Например, стрижка" />);
    expect(
      screen.getByPlaceholderText("Например, стрижка"),
    ).toBeInTheDocument();
  });
});
