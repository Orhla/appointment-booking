import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

type NumberFieldProps = {
  id: string;
  label: string;
  hint?: string;
  value: string;
  onChange: (value: string) => void;
  allowDecimal?: boolean;
  placeholder: string;
  required?: boolean;
};

export function NumberField({
  id,
  label,
  hint,
  value,
  onChange,
  allowDecimal = true,
  placeholder,
  required = false,
}: NumberFieldProps) {
  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    let raw = e.target.value;

    if (!allowDecimal) {
      const cleaned = raw.replace(/\D/g, "").replace(/^0+(?=\d)/, "");
      onChange(cleaned);
      return;
    }

    raw = raw.replace(/,/g, ".").replace(/[^0-9.]/g, "");

    const parts = raw.split(".");
    if (parts.length > 2) {
      raw = `${parts[0]}.${parts.slice(1).join("")}`;
    }

    if (raw.startsWith(".")) {
      raw = `0${raw}`;
    }

    raw = raw.replace(/^0+(?=\d)/, "");

    onChange(raw);
  };

  return (
    <div className="space-y-2">
      <Label htmlFor={id}>
        {label} {hint && <span className="text-muted-foreground">{hint}</span>}
      </Label>
      <Input
        id={id}
        type="text"
        inputMode={allowDecimal ? "decimal" : "numeric"}
        placeholder={placeholder}
        value={value}
        onChange={handleChange}
        required={required}
      />
    </div>
  );
}
