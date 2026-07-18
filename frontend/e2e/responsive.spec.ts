import { expect, test } from "@playwright/test";

const viewports = [
  { name: "desktop", width: 1440, height: 900 },
  { name: "compact", width: 1024, height: 768 },
  { name: "mobile", width: 390, height: 844 },
];

for (const viewport of viewports) {
  test(`${viewport.name} workspace has no overflow or unreachable navigation`, async ({
    page,
  }) => {
    await page.setViewportSize(viewport);
    await page.goto("/");
    await expect(
      page.getByRole("heading", { name: "研发运行中心" }),
    ).toBeVisible();

    const layout = await page.evaluate(() => {
      const workspace = document.querySelector(".workspace");
      const sidebar = document.querySelector(".sidebar");
      const mobile = document.querySelector(".mobile-navigation");
      const sidebarStyle = sidebar ? getComputedStyle(sidebar) : null;
      const mobileStyle = mobile ? getComputedStyle(mobile) : null;
      const workspaceRect = workspace?.getBoundingClientRect();
      const sidebarRect = sidebar?.getBoundingClientRect();
      return {
        overflow: document.documentElement.scrollWidth > window.innerWidth,
        sidebarVisible: sidebarStyle?.display !== "none",
        mobileVisible: mobileStyle?.display !== "none",
        desktopSeparated:
          sidebarStyle?.display === "none" ||
          !workspaceRect ||
          !sidebarRect ||
          sidebarRect.right <= workspaceRect.left,
        workspaceBottomPadding: workspace
          ? Number.parseFloat(getComputedStyle(workspace).paddingBottom)
          : 0,
        mobileHeight: mobile?.getBoundingClientRect().height ?? 0,
      };
    });

    expect(layout.overflow).toBe(false);
    expect(layout.desktopSeparated).toBe(true);
    if (viewport.width <= 700) {
      expect(layout.mobileVisible).toBe(true);
      expect(layout.workspaceBottomPadding).toBeGreaterThan(
        layout.mobileHeight,
      );
      for (const label of ["工作台", "任务", "工时", "产出", "更多"]) {
        await expect(
          page
            .locator(".mobile-navigation")
            .getByRole("link", { name: label }),
        ).toBeVisible();
      }
    } else {
      expect(layout.sidebarVisible).toBe(true);
    }
  });
}
