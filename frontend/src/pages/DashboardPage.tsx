import { Link } from "react-router";
import { useQuery } from "@tanstack/react-query";
import { fetchServices } from "@/api/services";
import { useAuth } from "@/auth/useAuth";
import { Badge } from "@/components/ui/badge";
import { buttonVariants } from "@/components/ui/button";
import { Button } from "@/components/ui/button";
import { CreateServiceForm } from "@/components/services/CreateServiceForm";
import { ServiceList } from "@/components/services/ServiceList";
import { ServiceListSkeleton } from "@/components/services/ServiceListSkeleton";

export function DashboardPage() {
  const { state, logout } = useAuth();

  const {
    data: services,
    isPending,
    isError,
  } = useQuery({
    queryKey: ["services"],
    queryFn: fetchServices,
  });

  if (state.status !== "authenticated") {
    return null;
  }

  const canCreateService =
    state.user.role === "master" || state.user.role === "admin";

  return (
    <div className="mx-auto max-w-4xl space-y-8 p-6">
      <header className="flex flex-wrap items-center justify-between gap-4 border-b pb-4">
        <div className="flex items-center gap-3">
          <h1 className="text-2xl font-bold">Услуги</h1>
          <Badge variant="secondary">{state.user.role}</Badge>
          <span className="text-sm text-muted-foreground">
            {state.user.email}
          </span>
        </div>

        <div className="flex items-center gap-2">
          <Link to="/public" className={buttonVariants({ variant: "ghost" })}>
            Публичная витрина
          </Link>
          <Button variant="outline" onClick={logout}>
            Выйти
          </Button>
        </div>
      </header>

      {canCreateService && <CreateServiceForm />}

      <section className="space-y-4">
        <h2 className="text-lg font-semibold">Список доступных услуг</h2>

        {isPending && <ServiceListSkeleton />}

        {isError && (
          <p className="text-sm text-destructive">
            Не удалось загрузить список услуг. Обновите страницу.
          </p>
        )}

        {!isPending && !isError && <ServiceList services={services} />}
      </section>
    </div>
  );
}
