import { filterParams } from './api.js?version=20261213'

export async function GenerateReport(api_uri, name, threshold, topic, postcode_area, beneficiary, uoa, uoa_name, funder) {
    const filters = filterParams(threshold, topic, postcode_area, beneficiary, uoa, uoa_name, funder);
    const link = document.createElement('a');
    link.download = name;
    link.href = api_uri + 'download_pdf?' + $.param(filters, true);
    document.body.appendChild(link);
    link.click();
    link.remove();
    return link;
}
