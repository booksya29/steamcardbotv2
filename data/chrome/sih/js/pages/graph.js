$(function () {
  DisplayGraph();
});

$('#bt_Start').click(function () {
  StartGettingHistory();
  return false;
});

$('#bt_Clear').click(function () {
  if (!confirm('Are you sure?')) {
    return false;
  }

  if (timer) {
    clearTimeout(timer);
  }
  chrome.storage.local.set({
    totalminus: 0,
    totalplus: 0,
    lastIdx: 0,
    totalRows: 0,
    graphdata: [],
  });
  return false;
});

$('#bt_Show').click(function () {
  ShowTable();
  $('#bt_Hide').show();
  return false;
});

$('#bt_Hide').click(function () {
  HideTable();
  $('#bt_Hide').hide();
  return false;
});

$('#bt_Fix').click(function () {
  FixData();
  return false;
});

$('#bt_Alltime').click(function () {
  drawdays = -1;
  DisplayGraph();
  $('#div_period a').removeClass('active');
  $(this).addClass('active');
  return false;
});

$('#bt_thisyear').click(function () {
  drawdays = 0;
  DisplayGraph();
  $('#div_period a').removeClass('active');
  $(this).addClass('active');
  return false;
});

$('#bt_30days').click(function () {
  drawdays = 30;
  DisplayGraph();
  $('#div_period a').removeClass('active');
  $(this).addClass('active');
  return false;
});

$('#bt_7days').click(function () {
  drawdays = 7;
  DisplayGraph();
  $('#div_period a').removeClass('active');
  $(this).addClass('active');
  return false;
});

$('#cbChartType').change(function () {
  DisplayGraph();
});

var fakeYear = 0;
var lastDate = null;
var drawdays = -1;
var monthName = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
var today = new Date();

var getDate = function (date) {
  var parts = date.split(' ');
  var day = parseInt(parts[0]);
  var month = monthName.indexOf(parts[1]);

  if (isNaN(day)) {
    day = parseInt(parts[1]);
    month = monthName.indexOf(parts[0]);
  }

  var rs = Date.UTC(fakeYear, month, day);
  if (rs > today || (lastDate && lastDate < rs)) {
    fakeYear--;
    rs = Date.UTC(fakeYear, month, day);
  }
  lastDate = rs;
  return rs;
};

const TWENTYFOUR_HOURS_IN_MILLISECONDS = 86400000;
var drawChart = function (data, subtext) {
  var categories = [],
    sold = [],
    buy = [],
    soldacc = [],
    buyacc = [],
    profitacc = [];
  fakeYear = new Date().getFullYear();
  lastDate = null;
  var startidx = 0;
  var accm = 0,
    accp = 0;

  for (var i = data.length - 1; i >= 0; i--) {
    var item = data[i];
    var date = getDate(item.date);
    item.fulldate = date;
  }

  let startDate = 0;
  let endDate = new Date(new Date(Date.now() + TWENTYFOUR_HOURS_IN_MILLISECONDS).toDateString()).getTime();

  if (drawdays > 0 && data.length) {
    startDate = endDate - drawdays * TWENTYFOUR_HOURS_IN_MILLISECONDS;
  } else if (drawdays == 0) {
    startDate = new Date(new Date().getFullYear(), 0, 1).getTime();
  }

  const filteredData = data.filter((item) => item.fulldate >= startDate && item.fulldate < endDate);

  for (var j = 0; j < filteredData.length; j++) {
    var item = filteredData[j];
    accm += item.totalm;
    accp -= item.totalp;

    item.accm = accm;
    item.accp = accp;

    sold.push({ x: item.fulldate, y: item.totalm / 100, count: item.countm });
    buy.push({ x: item.fulldate, y: item.totalp / 100, count: item.countp });

    soldacc.push({ x: item.fulldate, y: item.accm / 100, count: item.countm });
    buyacc.push({ x: item.fulldate, y: item.accp / 100, count: item.countp });
    profitacc.push({ x: item.fulldate, y: (item.accm + item.accp) / 100, count: item.countm + item.countp });
  }

  if (!sold.length && !buy.length) {
    // start period
    sold.push({ x: startDate, y: 0, count: 0 });
    buy.push({ x: startDate, y: 0, count: 0 });
    soldacc.push({ x: startDate, y: 0, count: 0 });
    buyacc.push({ x: startDate, y: 0, count: 0 });
    profitacc.push({ x: startDate, y: 0, count: 0 });

    // end period
    sold.push({ x: endDate, y: 0, count: 0 });
    buy.push({ x: endDate, y: 0, count: 0 });
    soldacc.push({ x: endDate, y: 0, count: 0 });
    buyacc.push({ x: endDate, y: 0, count: 0 });
    profitacc.push({ x: endDate, y: 0, count: 0 });
  }

  var chartType = $('#cbChartType').val();
  var isStep = chartType == 'step';

  $('#divChart').highcharts({
    chart: {
      zoomType: 'x',
      type: isStep ? null : chartType,
      resetZoomButton: {
        position: {
          align: 'right',
          verticalAlign: 'top',
          x: -420,
          y: -40,
        },
      },
      height: window.innerHeight - 37,
    },
    title: {
      text: 'Steam community market graph',
      x: -20, //center
    },
    subtitle: {
      text: subtext,
      x: -20,
    },
    xAxis: {
      labels: {
        rotation: 45,
        y: 30,
      },
      type: 'datetime',
      minTickInterval: 24 * 3600 * 1000,
    },
    yAxis: {
      title: {
        text: 'Total',
      },
      plotLines: [
        {
          value: 0,
          width: 1,
          color: '#808080',
        },
      ],
    },
    legend: {
      layout: 'horizontal',
      align: 'right',
      verticalAlign: 'top',
      // x: 60,
      y: 5,
      shadow: '#000',
      floating: true,
    },
    tooltip: {
      crosshairs: true,
      shared: true,
      formatter: function () {
        var rs = '<strong>' + new Date(this.x).toDateString() + '</strong>';
        var points = this.points;
        var total = 0,
          totalcount = 0;
        for (var i = 0; i < points.length; i++) {
          var point = points[i].point;
          rs +=
            '<br /><span style="color:' +
            point.series.color +
            '">' +
            point.series.name +
            '</span>: ' +
            point.y +
            ' (' +
            point.options.count +
            ')';
          if (point.series.name === 'Bought' || point.series.name === 'Sold') {
            const delimiter = point.series.name === 'Bought' ? -1 : 1;
            total += delimiter * point.y;
            totalcount += point.options.count;
          }
        }
        if (total != 0) {
          rs +=
            '<br /><span style="color:' +
            (total < 0 ? 'red' : 'blue') +
            '">Profit</span>: ' +
            total.toFixed(2) +
            ' (' +
            totalcount +
            ')';
        }

        return rs;
      },
    },
    plotOptions: {
      spline: {
        lineWidth: 2,
        states: {
          hover: {
            lineWidth: 3,
          },
        },
        marker: {
          enabled: false,
        },
      },
      line: {
        marker: {
          enabled: !isStep,
        },
      },
    },
    series: [
      {
        step: isStep,
        name: 'Sold',
        data: sold,
        turboThreshold: 1000000,
      },
      {
        step: isStep,
        name: 'Bought',
        data: buy,
        turboThreshold: 1000000,
      },
      {
        step: isStep,
        name: 'Acc. sold',
        data: soldacc,
        visible: false,
        turboThreshold: 1000000,
      },
      {
        step: isStep,
        name: 'Acc. bought',
        data: buyacc,
        visible: false,
        turboThreshold: 1000000,
      },
      {
        step: isStep,
        name: 'Acc. profit',
        data: profitacc,
        visible: false,
        turboThreshold: 1000000,
      },
    ],
  });
};

var DisplayGraph = function () {
  chrome.storage.local.get(
    {
      totalminus: 0,
      totalplus: 0,
      lastIdx: 0,
      totalRows: 0,
      graphdata: [],
    },
    function (items) {
      var strRes =
        'Total scanned: ' +
        items.lastIdx +
        '/' +
        items.totalRows +
        ' - Sold: ' +
        items.totalminus +
        ' - Bought: ' +
        items.totalplus +
        ' - Profit: ' +
        Math.round((items.totalminus - items.totalplus) * 100) / 100;
      drawChart(items.graphdata, strRes);
    }
  );
};

/*---------------------------------------------------------------------*/

var numOfRowGet = 20,
  tmdelay = 3000;
var isRunning = false;
var timer = null;
var regHis =
  /<div class="market_listing_left_cell market_listing_gainorloss">\s*?([\+\-])\s*?<\/div>[\s\S]+?<span class="market_listing_price">([\s\S]+?)<\/span>[\s\S]+?<div class="market_listing_right_cell market_listing_listed_date can_combine">([\s\S]+?)<\/div>/gim;
//var regHis = /<div class="market_listing_left_cell market_listing_gainorloss">\s+?([\+\-])\s+?<\/div>[\s\S]+?<span class="market_listing_price">([\s\S]+?)<\/span>[\s\S]+?<div class="market_listing_right_cell market_listing_listed_date">([\s\S]+?)<\/div>[\s\S]+?<div class="market_listing_right_cell market_listing_listed_date">([\s\S]+?)<\/div>/gmi;

var joinData = function (arr, idx1, idx2) {
  var it1 = arr[idx1],
    it2 = arr[idx2];
  it1.countm += it2.countm;
  it1.countp += it2.countp;
  it1.totalm += it2.totalm;
  it1.totalp += it2.totalp;
  arr[idx1] = it1;
  arr.splice(idx2, 1);
};

var FixData = function () {
  chrome.storage.local.get(
    {
      totalminus: 0,
      totalplus: 0,
      lastIdx: 0,
      totalRows: 0,
      graphdata: [],
    },
    function (items) {
      var strRes =
        'Total scanned: ' +
        items.lastIdx +
        '/' +
        items.totalRows +
        ' - Sold: ' +
        items.totalminus +
        ' - Bought: ' +
        items.totalplus +
        ' - Profit: ' +
        Math.round((items.totalminus - items.totalplus) * 100) / 100;
      var ngraph = items.graphdata;

      for (var i = 0; i < ngraph.length; i++) {
        for (var j = i + 1; j < ngraph.length && j < i + 3; j++) {
          if (ngraph[i].date == ngraph[j].date) {
            joinData(ngraph, i, j);
          }
        }
      }

      chrome.storage.local.set(
        {
          graphdata: ngraph,
        },
        function () {}
      );

      drawChart(ngraph, strRes);
      //$('#spanGraphData').html(strRes);
    }
  );
};

var ShowTable = function () {
  chrome.storage.local.get(
    {
      totalminus: 0,
      totalplus: 0,
      lastIdx: 0,
      totalRows: 0,
      graphdata: [],
    },
    function (items) {
      var strRes =
        'Total scanned: ' +
        items.lastIdx +
        '/' +
        items.totalRows +
        ' - Sold: ' +
        items.totalminus +
        ' - Bought: ' +
        items.totalplus +
        ' - Profit: ' +
        Math.round((items.totalminus - items.totalplus) * 100) / 100;
      var ngraph = items.graphdata;
      strRes +=
        '<table border="1" class="table"><thead><tr><th>Date</th><th colspan="2">Sold</th><th>Acc. sold</th><th colspan="2">Bought</th><th>Acc. bought</th><th>Profit</th><th>Acc. profit</th></tr></thead><tbody>';
      var accm = 0,
        accp = 0;

      for (var i = 0; i < ngraph.length; i++) {
        accm += ngraph[i].totalm;
        accp += ngraph[i].totalp;

        strRes +=
          '<tr><td>' +
          ngraph[i].date +
          '</td><td>' +
          ngraph[i].totalm / 100 +
          '</td><td>' +
          ngraph[i].countm +
          '</td><td>' +
          accm / 100 +
          '</td><td>' +
          ngraph[i].totalp / 100 +
          '</td><td>' +
          ngraph[i].countp +
          '</td><td>' +
          accp / 100 +
          '</td><td>' +
          ((ngraph[i].totalm - ngraph[i].totalp) / 100).toFixed(2) +
          '</td><td>' +
          ((accm - accp) / 100).toFixed(2) +
          '</td></tr>';
      }
      strRes += '</tbody></table>';
      $('#spanGraphData').html(strRes);
    }
  );
};

var HideTable = function () {
  $('#spanGraphData').text('');
};

var StartGettingHistory = function () {
  if (isRunning) {
    return;
  }
  if (timer) {
    clearTimeout(timer);
  }
  chrome.storage.local.get(
    {
      lastIdx: 0,
    },
    function (items) {
      isRunning = true;
      GetPriceHistory(items.lastIdx);
    }
  );
};

var ProcessPriceData = function (res) {
  if (!res || !res.total_count) {
    console.error('Steam error or empty response');
    numOfRowGet = 10;
    timer = setTimeout(StartGettingHistory, tmdelay * 2);
    return;
  }

  var htmlres = res.results_html;

  chrome.storage.local.get(
    {
      totalminus: 0,
      totalplus: 0,
      graphdata: [],
    },
    function (items) {
      var batchTotalM = 0; // в копейках
      var batchTotalP = 0; // в копейках
      var batchGraph = [];

      var m;
      regHis.lastIndex = 0;

      while ((m = regHis.exec(htmlres))) {
        var sign = m[1].trim(); // + или -
        var priceRaw = m[2].trim(); // цена строкой
        var dateRaw = m[3].trim(); // дата (например, "14 Apr")

        var priceInCents = parsePriceToInt(priceRaw);
        if (isNaN(priceInCents)) priceInCents = 0;

        // Группировка по датам для графика
        if (batchGraph.length === 0 || batchGraph[batchGraph.length - 1].date !== dateRaw) {
          batchGraph.push({ date: dateRaw, totalp: 0, totalm: 0, countp: 0, countm: 0 });
        }

        var currentDay = batchGraph[batchGraph.length - 1];
        if (sign === '-') {
          batchTotalM += priceInCents;
          currentDay.totalm += priceInCents;
          currentDay.countm += 1;
        } else {
          batchTotalP += priceInCents;
          currentDay.totalp += priceInCents;
          currentDay.countp += 1;
        }
      }

      batchGraph = batchGraph.reverse();
      var mergedGraph = items.graphdata || [];

      batchGraph.forEach(function (newDay) {
        if (mergedGraph.length > 0 && mergedGraph[mergedGraph.length - 1].date === newDay.date) {
          mergedGraph[mergedGraph.length - 1].totalm += newDay.totalm;
          mergedGraph[mergedGraph.length - 1].totalp += newDay.totalp;
          mergedGraph[mergedGraph.length - 1].countm += newDay.countm;
          mergedGraph[mergedGraph.length - 1].countp += newDay.countp;
        } else {
          mergedGraph.push(newDay);
        }
      });

      // Конвертируем из Float в Int для точности при расчете, потом обратно в Float для совместимости
      var oldTotalM = Math.round(items.totalminus * 100);
      var oldTotalP = Math.round(items.totalplus * 100);

      var finalTotalM = (oldTotalM + batchTotalM) / 100;
      var finalTotalP = (oldTotalP + batchTotalP) / 100;

      chrome.storage.local.set(
        {
          totalminus: finalTotalM,
          totalplus: finalTotalP,
          lastIdx: res.total_count - res.start,
          totalRows: res.total_count,
          graphdata: mergedGraph,
        },
        function () {
          if (typeof DisplayGraph === 'function') DisplayGraph();
        }
      );

      if (numOfRowGet < 100) numOfRowGet += 10;
      if (res.start > 0) {
        timer = setTimeout(StartGettingHistory, tmdelay);
      }
    }
  );
};

var GetPriceHistory = function (startIdx) {
  if (typeof startIdx != 'undefined') {
    $.ajax({
      url: 'https://steamcommunity.com/market/myhistory/render/',
      data: { start: 0, count: 1, l: 'en' },
      success: function (sres) {
        timer = setTimeout(function () {
          if (sres.success) {
            var start = sres.total_count - numOfRowGet - startIdx,
              pcount = numOfRowGet;
            if (start < 0) {
              pcount = numOfRowGet + start;
              start = 0;
            }
            if (pcount > 0) {
              $.ajax({
                url: 'https://steamcommunity.com/market/myhistory/render/',
                data: { start: start, count: pcount, l: 'en' },
                success: function (res) {
                  if (res.success) {
                    ProcessPriceData(res);
                  }
                },
                error: function (res) {
                  console.error('error');
                  isRunning = false;
                  timer = setTimeout(function () {
                    StartGettingHistory();
                  }, 30000);
                },
                complete: function (res) {
                  isRunning = false;
                },
              });
            }
          }
        }, tmdelay);
      },
      error: function (res) {
        console.error('error');
        isRunning = false;
        timer = setTimeout(function () {
          StartGettingHistory();
        }, 30000);
      },
    });
  }
};

var parsePriceToInt = function (priceStr) {
  if (!priceStr) return 0;

  // Очищаем от HTML-сущностей типа &#1091; и лишних пробелов
  var clean = priceStr.replace(/&#\d+?;/g, '').replace(/\s/g, '');

  // Оставляем только цифры и разделители (.,)
  clean = clean.replace(/[^\d.,]/g, '');

  // Ищем копейки (последние 2 цифры после точки или запятой)
  var match = clean.match(/[.,](\d{2})$/);
  if (match) {
    var cents = match[1];
    // Убираем разделители из целой части
    var integerPart = clean.substring(0, clean.length - 3).replace(/[.,]/g, '');
    return parseInt(integerPart + cents, 10);
  } else {
    // Если копеек нет (целое число)
    return parseInt(clean.replace(/[.,]/g, ''), 10) * 100;
  }
};
