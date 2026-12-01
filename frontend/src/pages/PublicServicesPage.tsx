import { Link } from "react-router";
import { useQuery } from "@tanstack/react-query";
import { fetchServices } from "@/api/services";
import { useAuth } from "@/auth/useAuth";
import { buttonVariants } from "@/components/ui/button";
import { ServiceList } from "@/components/services/ServiceList";
import { ServiceListSkeleton } from "@/components/services/ServiceListSkeleton";

export function PublicServicesPage() {
  const { state } = useAuth();
  const {
    data: services,
    isPending,
    isError,
  } = useQuery({
    queryKey: ["services"],
    queryFn: fetchServices,
  });

  return (
    <div className="mx-auto max-w-4xl space-y-6 p-6">
      <header className="flex flex-wrap items-center justify-between gap-4 border-b pb-4">
        <div>
          <h1 className="text-2xl font-bold">Витрина услуг</h1>
          <p className="text-sm text-muted-foreground">
            Доступные услуги и стоимость
          </p>
        </div>

        <div className="flex items-center gap-2">
          {state.status === "authenticated" ? (
            <Link to="/" className={buttonVariants()}>
              В личный кабинет
            </Link>
          ) : (
            <>
              <Link
                to="/login"
                className={buttonVariants({ variant: "outline" })}
              >
                Войти
              </Link>
              <Link to="/register" className={buttonVariants()}>
                Регистрация
              </Link>
            </>
          )}
        </div>
      </header>

      {isPending && <ServiceListSkeleton />}

      {isError && (
        <p className="text-center text-destructive">
          Не удалось загрузить список услуг.
        </p>
      )}

      {!isPending && !isError && <ServiceList services={services} />}
    </div>
  );
}
