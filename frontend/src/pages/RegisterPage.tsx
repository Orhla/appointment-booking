import { useState, type SubmitEvent } from "react";
import { Link } from "react-router";
import axios from "axios";
import { AlertCircle } from "lucide-react";
import { useAuth } from "@/auth/useAuth";
import { AuthCard } from "@/components/auth/AuthCard";
import { SubmitButton } from "@/components/SubmitButton";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { CardContent, CardFooter } from "@/components/ui/card";

export function RegisterPage() {
  const { register } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (e: SubmitEvent<HTMLFormElement>) => {
    e.preventDefault();
    setError(null);
    setIsSubmitting(true);

    try {
      await register(email.trim(), password);
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.status === 409) {
        setError("Пользователь с таким email уже зарегистрирован");
      } else if (axios.isAxiosError(err) && err.response?.status === 422) {
        setError("Проверьте корректность email и длину пароля");
      } else {
        setError("Не удалось зарегистрироваться. Попробуйте позже.");
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <AuthCard
      title="Регистрация"
      description="Создайте аккаунт клиента для записи на услуги"
    >
      <form onSubmit={handleSubmit}>
        <CardContent className="space-y-4">
          {error && (
            <Alert variant="destructive">
              <AlertCircle className="size-4" />
              <AlertDescription>{error}</AlertDescription>
            </Alert>
          )}

          <div className="space-y-2">
            <Label htmlFor="email">Email</Label>
            <Input
              id="email"
              type="email"
              autoComplete="email"
              placeholder="name@example.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>

          <div className="space-y-2">
            <Label htmlFor="password">Пароль</Label>
            <Input
              id="password"
              type="password"
              autoComplete="new-password"
              minLength={8}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>
        </CardContent>

        <CardFooter className="flex flex-col space-y-4 pt-6">
          <SubmitButton
            isPending={isSubmitting}
            idleText="Зарегистрироваться"
            pendingText="Регистрация..."
          />

          <div className="text-center text-sm text-muted-foreground">
            Уже есть аккаунт?{" "}
            <Link to="/login" className="underline hover:text-primary">
              Войти
            </Link>
            {" · "}
            <Link to="/public" className="underline hover:text-primary">
              Витрина услуг
            </Link>
          </div>
        </CardFooter>
      </form>
    </AuthCard>
  );
}
