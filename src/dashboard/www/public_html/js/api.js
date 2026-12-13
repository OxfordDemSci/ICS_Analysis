const INIT_PATH = 'init?version=20261213';

export function getInitData(api_url) {

    if (api_url.substr(-1) !== '/')
        api_url += '/';
    const fullUrl = api_url + INIT_PATH;

    var result = "";
    $.ajax({
        url: fullUrl,
        async: false,
        type: 'get',
        dataType: 'json',
        success: function (data) {
            result = data;
        },
        error: function (xhr, ajaxOptions, thrownError) {
            console.log(xhr.status);
            console.log(thrownError);
        }
    });
    return result;
}

// Charts, the case study table and downloads must use the same country rules.
export function filterParams(threshold, topic, postcode_area, beneficiary, uoa, uoa_name, funder) {
    const filters = {threshold, topic, postcode_area, beneficiary, uoa: uoa === "All" ? null : uoa, uoa_name, funder};
    for (const key of Object.keys(filters)) {
        if (filters[key] == null || filters[key] === "") delete filters[key];
    }
    for (const input of document.querySelectorAll('#beneficiaryOptions input')) {
        filters[input.name] = input.checked;
    }
    return filters;
}

export function get_ics_data(api_url,
                             threshold,
                             topic,
                             postcode_area,
                             beneficiary,
                             uoa,
                             uoa_name,
                             funder,
                             table_page,
                             items_per_page) {

    if (api_url.substr(-1) !== '/')
        api_url += '/';
    const data = filterParams(threshold, topic, postcode_area, beneficiary, uoa, uoa_name, funder);
    if (table_page != null) data.table_page = table_page;
    if (items_per_page != null) data.items_per_page = items_per_page;

    return new Promise((resolve, reject) => {
        $.ajax({
            url: api_url + "get_ics_data",
            type: 'get',
            data: data,
            traditional: true,
            beforeSend: function (jqXHR, settings) {
                let url = settings.url + "?" + settings.data;
                //console.log(url);
            },
            success: function (data) {
                resolve(data);
            },
            error: function (error) {
                reject(error);
            }
        });
    });
}

export function getInitData2(api_url) {

    if (api_url.substr(-1) !== '/')
        api_url += '/';
    const fullUrl = api_url + INIT_PATH;

    return new Promise((resolve, reject) => {
        $.ajax({
            url: fullUrl,
            async: false,
            type: 'get',
            success: function (data) {
                resolve(data);
            },
            error: function (error) {
                reject(error);
            }
        });
    });

}


export function getGlobalBoundary() {

    var result = "";
    $.ajax({
        url: "./data/global_map.geojson",
        async: false,
        type: 'get',
        dataType: 'json',
        success: function (data) {
            result = data;
        },
        error: function (xhr, ajaxOptions, thrownError) {
            console.log(xhr.status);
            console.log(thrownError);
        }
    });
    return result;
}


export function getUKPostCodeAreasBoundary() {

    var result = "";
    $.ajax({
        url: "./data/UK_postcode_area_v7.geojson",
        async: false,
        type: 'get',
        dataType: 'json',
        success: function (data) {
            result = data;
        },
        error: function (xhr, ajaxOptions, thrownError) {
            console.log(xhr.status);
            console.log(thrownError);
        }
    });
    return result;
}
