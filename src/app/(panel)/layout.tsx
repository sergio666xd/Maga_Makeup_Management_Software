import { SessionPanel } from "@/components/session-panel";

export default function PanelLayout({ children }: LayoutProps<"/">) {
  return <SessionPanel>{children}</SessionPanel>;
}
