import rawSiteInfo from "../../public/0user.json";

export interface ContactLink {
    label: string;
    text: string;
    href: string;
    target?: string;
    rel?: string;
    /** base64 of the reversed address; decoded client-side so it never appears in HTML */
    protect?: string;
}

export interface SiteMeta {
    name: string;
    url: string;
    title: string;
    description: string;
    locale?: string;
    ogImage?: string;
}

export interface SiteInfo {
    name: string;
    role?: string;
    site: SiteMeta;
    contacts: ContactLink[];
    home: { bio: string; note?: string };
}

export const info: SiteInfo = rawSiteInfo as SiteInfo;

export const contacts = info.contacts;

export default info;