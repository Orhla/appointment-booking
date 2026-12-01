import { useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { createService } from "@/api/services";
import type { ServiceCreate } from "@/api/services";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { NumberField } from "@/components/services/fields/NumberField";
import { TextField } from "@/components/services/fields/TextField";
import { SubmitButton } from "@/components/SubmitButton";

type FormState = {
  name: string;
  duration_min: string;
  price: string;
};

const INITIAL_FORM_STATE: FormState = {
  name: "",
  duration_min: "60",
  price: "",
};

export function CreateServiceForm() {
  const queryClient = useQueryClient();
  const [form, setForm] = useState<FormState>(INITIAL_FORM_STATE);

  const mutation = useMutation({
    mutationFn: createService,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["services"] });
      setForm(INITIAL_FORM_STATE);
    },
  });

  function handleSubmit(e: React.SubmitEvent<HTMLFormElement>) {
    e.preventDefault();

    const payload: ServiceCreate = {
      name: form.name.trim(),
      duration_min: Number(form.duration_min) || 0,
      price: Number(form.price) || 0,
    };

    mutation.mutate(payload);
  }

  const parsedPrice = Number(form.price);
  const priceHint =
    form.price && !Number.isNaN(parsedPrice) && parsedPrice > 0
      ? `(${parsedPrice.toLocaleString("ru-RU")} руб.)`
      : undefined;

  return (
    <Card className="max-w-sm">
      <CardHeader>
        <CardTitle className="text-xl">Добавить услугу</CardTitle>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          <TextField
            id="service-name"
            label="Название"
            placeholder="Например, стрижка"
            value={form.name}
            onChange={(name) => setForm({ ...form, name })}
            required
          />

          <NumberField
            id="service-duration"
            label="Длительность (мин)"
            placeholder="60"
            allowDecimal={false}
            value={form.duration_min}
            onChange={(duration_min) => setForm({ ...form, duration_min })}
            required
          />

          <NumberField
            id="service-price"
            label="Цена"
            hint={priceHint}
            placeholder="0"
            value={form.price}
            onChange={(price) => setForm({ ...form, price })}
            required
          />

          <SubmitButton
            isPending={mutation.isPending}
            idleText="Добавить"
            pendingText="Добавление..."
          />

          {mutation.isError && (
            <p className="text-sm text-destructive">
              Не удалось добавить услугу. Попробуйте еще раз.
            </p>
          )}
        </form>
      </CardContent>
    </Card>
  );
}
