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

export function LoginPage() {
  const { login } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (e: SubmitEvent<HTMLFormElement>) => {
    e.preventDefault();
    setError(null);
    setIsSubmitting(true);

    try {
      await login(email.trim(), password);
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.status === 401) {
        setError("Неверный email или пароль");
      } else {
        setError("Не удалось войти. Попробуйте позже.");
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <AuthCard
      title="Вход"
      description="Введите email и пароль для входа в систему"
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
              autoComplete="current-password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>
        </CardContent>

        <CardFooter className="flex flex-col space-y-4 pt-6">
          <SubmitButton
            isPending={isSubmitting}
            idleText="Войти"
            pendingText="Вход..."
          />

          <div className="text-center text-sm text-muted-foreground">
            Нет аккаунта?{" "}
            <Link to="/register" className="underline hover:text-primary">
              Регистрация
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
