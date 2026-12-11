import NavItem from "./nav-item";

export default function Footer() {
  return (
    <footer className="border-t border-white/15 px-8 py-6 md:px-16">
      <div className="flex flex-col gap-3 text-sm text-white/60 md:flex-row md:items-center md:justify-between">
        <NavItem href="https://vanderpump.tech">Made by Vanderpump Tech</NavItem>
        <p>Films modelled, lit and rendered in Blender.</p>
      </div>
    </footer>
  );
}
