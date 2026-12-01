import { Link } from "react-router";
import { Loader2, ServerCrash, ShieldAlert } from "lucide-react";
import { Button, buttonVariants } from "@/components/ui/button";
import {
  Card,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

export function FullPageLoader() {
  return (
    <div role="status" className="flex min-h-dvh items-center justify-center">
      <Loader2 className="size-8 animate-spin text-muted-foreground" />
      <span className="sr-only">Загрузка...</span>
    </div>
  );
}

export function ForbiddenPage() {
  return (
    <div className="flex min-h-dvh items-center justify-center p-4">
      <Card className="w-full max-w-md text-center">
        <CardHeader>
          <div className="mx-auto mb-2 flex size-12 items-center justify-center rounded-full bg-destructive/10">
            <ShieldAlert className="size-6 text-destructive" />
          </div>
          <CardTitle className="text-2xl">Нет доступа</CardTitle>
          <CardDescription>
            У вашей учетной записи недостаточно прав для просмотра этой
            страницы.
          </CardDescription>
        </CardHeader>
        <CardFooter className="justify-center">
          <Link to="/" className={buttonVariants()}>
            Вернуться на главную
          </Link>
        </CardFooter>
      </Card>
    </div>
  );
}

export function AuthErrorPage() {
  return (
    <div className="flex min-h-dvh items-center justify-center p-4">
      <Card className="w-full max-w-md text-center">
        <CardHeader>
          <div className="mx-auto mb-2 flex size-12 items-center justify-center rounded-full bg-destructive/10">
            <ServerCrash className="size-6 text-destructive" />
          </div>
          <CardTitle className="text-2xl">Ошибка соединения</CardTitle>
          <CardDescription>
            Не удалось проверить сессию. Возможно, сервер временно недоступен.
          </CardDescription>
        </CardHeader>
        <CardFooter className="justify-center">
          <Button onClick={() => window.location.reload()}>
            Попробовать снова
          </Button>
        </CardFooter>
      </Card>
    </div>
  );
}
