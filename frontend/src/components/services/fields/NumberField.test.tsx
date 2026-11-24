import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, it, expect, vi } from "vitest";
import { NumberField } from "@/components/services/fields/NumberField";

const baseProps = {
  id: "price",
  label: "Цена",
  placeholder: "0",
  value: "",
  onChange: () => {},
};

describe("NumberField", () => {
  it("связывает label с input", () => {
    render(<NumberField {...baseProps} />);
    expect(screen.getByLabelText(/Цена/)).toBeInTheDocument();
  });

  it("показывает hint рядом с label", () => {
    render(<NumberField {...baseProps} hint="(₽)" />);
    expect(screen.getByText("(₽)")).toBeInTheDocument();
  });

  it("вызывает onChange со строкой при вводе числа", async () => {
    const user = userEvent.setup();
    const onChange = vi.fn();
    render(<NumberField {...baseProps} onChange={onChange} />);

    await user.type(screen.getByLabelText(/Цена/), "5");

    expect(onChange).toHaveBeenCalledWith("5");
  });

  it("использует type='text' и корректный inputMode для мобильных клавиатур", () => {
    const { rerender } = render(
      <NumberField {...baseProps} allowDecimal={true} />,
    );
    const input = screen.getByLabelText(/Цена/);

    expect(input).toHaveAttribute("type", "text");
    expect(input).toHaveAttribute("inputMode", "decimal");

    rerender(<NumberField {...baseProps} allowDecimal={false} />);
    expect(input).toHaveAttribute("inputMode", "numeric");
  });

  it("отображает '0', если передано значение '0'", () => {
    render(<NumberField {...baseProps} value="0" />);
    expect(screen.getByLabelText(/Цена/)).toHaveValue("0");
  });

  it("заменяет запятую на точку и отбрасывает второй разделитель", async () => {
    const user = userEvent.setup();
    const onChange = vi.fn();
    render(<NumberField {...baseProps} onChange={onChange} />);

    const input = screen.getByLabelText(/Цена/);
    await user.click(input);
    await user.paste("12,5.4");

    expect(onChange).toHaveBeenLastCalledWith("12.54");
  });

  it("убирает лишние ведущие нули, но сохраняет '0.5'", async () => {
    const user = userEvent.setup();
    const onChange = vi.fn();
    render(<NumberField {...baseProps} onChange={onChange} />);

    const input = screen.getByLabelText(/Цена/);
    await user.click(input);

    await user.paste("005");
    expect(onChange).toHaveBeenLastCalledWith("5");

    await user.paste("0.5");
    expect(onChange).toHaveBeenLastCalledWith("0.5");
  });

  it("игнорирует разделитель при allowDecimal={false}", async () => {
    const user = userEvent.setup();
    const onChange = vi.fn();
    render(
      <NumberField {...baseProps} allowDecimal={false} onChange={onChange} />,
    );

    const input = screen.getByLabelText(/Цена/);
    await user.click(input);
    await user.paste("12.5");

    expect(onChange).toHaveBeenLastCalledWith("125");
  });
});
