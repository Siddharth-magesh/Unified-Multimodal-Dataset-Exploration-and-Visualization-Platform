import { useLayoutEffect, useRef, type MouseEvent, type ReactNode, type RefObject, type ReactElement } from "react";
import { X } from "lucide-react";

type modal_props = {
  title: string;
  close: () => void;
  children: ReactNode;
  wide?: boolean;
};

export function Modal({ title, close, children, wide }: modal_props): ReactElement {
  const element: RefObject<HTMLDialogElement | null> = useRef<HTMLDialogElement>(null);
  useLayoutEffect((): (() => void) => {
    const dialog: HTMLDialogElement = element.current!;
    const opener: Element | null = document.activeElement;
    dialog.showModal();
    return (): void => {
      dialog.close();
      if (opener instanceof HTMLElement && opener.isConnected) {
        opener.focus({ preventScroll: true });
      }
    };
  }, []);
  return (
    <dialog ref={element} aria-labelledby="modal_heading" className={wide ? "wide" : ""}
      onCancel={close} onClick={(event: MouseEvent<HTMLDialogElement>): void => {
        if (event.target === event.currentTarget) close();
      }}>
      <div className="dialog_body">
        <div className="section_heading">
          <h2 id="modal_heading">{title}</h2>
          <button className="icon_button" onClick={close} aria-label="Close dialog"><X /></button>
        </div>
        {children}
      </div>
    </dialog>
  );
}
