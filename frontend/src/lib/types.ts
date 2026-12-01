export type Service = {
  id: number;
  name: string;
  duration_min: number;
  price: number;
};

export type Role = "client" | "master" | "admin";

export type User = {
  id: number;
  email: string;
  role: Role;
};
