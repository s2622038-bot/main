from datetime import datetime
import flet as ft
import requests

AREA_URL = "https://www.jma.go.jp/bosai/common/const/area.json"
FORECAST_URL = (
    "https://www.jma.go.jp/bosai/forecast/data/forecast/{area_code}.json"
)


# 天気文言からアイコンを返すヘルパー関数
def get_weather_icon(weather_text: str):
  if "雪" in weather_text:
    return ft.Icons.AC_UNIT, ft.Colors.LIGHT_BLUE_200
  elif "雨" in weather_text:
    return ft.Icons.WATER_DROP, ft.Colors.BLUE_400
  elif "晴" in weather_text and "曇" in weather_text:
    return ft.Icons.WB_CLOUDY, ft.Colors.AMBER_300
  elif "晴" in weather_text:
    return ft.Icons.WB_SUNNY, ft.Colors.ORANGE_400
  elif "曇" in weather_text:
    return ft.Icons.CLOUD, ft.Colors.GREY_400
  else:
    return ft.Icons.WB_SUNNY_OUTLINED, ft.Colors.WHITE


def main(page: ft.Page):
  page.title = "気象庁API 天気予報アプリ"
  page.theme_mode = ft.ThemeMode.DARK
  page.padding = 20
  page.scroll = ft.ScrollMode.AUTO

  # 1. 地域一覧（都道府県）の取得
  try:
    area_json = requests.get(AREA_URL).json()
    offices = area_json["offices"]  # {"130000": {"name": "東京都", ...}, ...}
  except Exception as e:
    page.add(ft.Text(f"地域データの取得に失敗しました: {e}", color=ft.Colors.RED))
    return

  # ドロップダウン用の選択肢を作成
  dropdown_options = [
      ft.dropdown.Option(key=code, text=info["name"])
      for code, info in offices.items()
  ]

  title_text = ft.Text(
      "東京都 の天気予報", size=26, weight=ft.FontWeight.BOLD
  )
  update_time_text = ft.Text("", size=12, color=ft.Colors.GREY_400)

  # ResponsiveRow: 画面幅に応じてカードを並べるコンテナ
  forecast_cards = ft.ResponsiveRow(run_spacing=12, spacing=12)

  # 詳細情報（ExpansionTile + ListTile）を入れるコンテナ
  detail_tiles = ft.Column(spacing=10)

  def load_forecast(area_code: str):
    area_name = offices[area_code]["name"]
    title_text.value = f"{area_name} の天気予報"
    forecast_cards.controls.clear()
    detail_tiles.controls.clear()
    page.update()

    try:
      url = FORECAST_URL.format(area_code=area_code)
      data_json = requests.get(url).json()

      # 発表時刻の整形
      report_dt = datetime.fromisoformat(data_json[0]["reportDatetime"])
      update_time_text.value = (
          f"発表日時: {report_dt.strftime('%Y年%m月%d日 %H:%M')}"
      )

      # 短期予報（今日・明日・明後日）の取得
      short_term = data_json[0]["timeSeries"]
      time_defines = short_term[0]["timeDefines"]  # 日付リスト
      areas_weather = short_term[0]["areas"]  # エリアごとの天気・風・波

      # 降水確率の取得（timeSeries[1]）
      areas_pops = short_term[1]["areas"] if len(short_term) > 1 else []
      pop_times = short_term[1]["timeDefines"] if len(short_term) > 1 else []

      # エリア（例：東京地方、伊豆諸島など）ごとに ExpansionTile を作成
      for idx, area in enumerate(areas_weather):
        sub_area_name = area["area"]["name"]
        weathers = area.get("weathers", [])
        winds = area.get("winds", [])
        waves = area.get("waves", [])

        # メインカード（先頭エリアの各日予報を ResponsiveRow に並べる）
        if idx == 0:
          for d_i, t_str in enumerate(time_defines):
            if d_i >= len(weathers):
              break
            dt = datetime.fromisoformat(t_str)
            date_label = dt.strftime("%m/%d (%a)")
            w_text = weathers[d_i].replace(" ", " ")
            icon_name, icon_color = get_weather_icon(w_text)

            card = ft.Container(
                col={"xs": 12, "sm": 6, "md": 4},  # スマホ1列 / タブレット2列 / PC3列
                bgcolor=ft.Colors.BLUE_GREY_900,
                border_radius=12,
                padding=16,
                content=ft.Column(
                    [
                        ft.Text(
                            date_label,
                            size=16,
                            weight=ft.FontWeight.BOLD,
                            color=ft.Colors.CYAN_200,
                        ),
                        ft.Row(
                            [
                                ft.Icon(icon_name, color=icon_color, size=36),
                                ft.Text(
                                    w_text, size=14, expand=True, max_lines=3
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.START,
                        ),
                    ],
                    spacing=10,
                ),
            )
            forecast_cards.controls.append(card)

        # 詳細リスト（ExpansionTile の中に ListTile を配置）
        inner_list_tiles = []
        for d_i, t_str in enumerate(time_defines):
          if d_i >= len(weathers):
            break
          dt = datetime.fromisoformat(t_str)
          date_str = dt.strftime("%m月%d日")
          w_text = weathers[d_i].replace(" ", " ")
          wind_text = winds[d_i].replace(" ", " ") if d_i < len(winds) else "-"
          wave_text = waves[d_i].replace(" ", " ") if d_i < len(waves) else "-"
          icon_name, icon_color = get_weather_icon(w_text)

          inner_list_tiles.append(
              ft.ListTile(
                  leading=ft.Icon(icon_name, color=icon_color),
                  title=ft.Text(
                      f"{date_str}：{w_text}", weight=ft.FontWeight.BOLD
                  ),
                  subtitle=ft.Text(f"風: {wind_text} / 波: {wave_text}"),
              )
          )

        # 降水確率も ListTile で追加
        if idx < len(areas_pops):
          pops = areas_pops[idx].get("pops", [])
          pop_str_list = []
          for p_i, p_val in enumerate(pops):
            if p_i < len(pop_times):
              pt = datetime.fromisoformat(pop_times[p_i]).strftime("%H時〜")
              pop_str_list.append(f"{pt}: {p_val}%")
          if pop_str_list:
            inner_list_tiles.append(
                ft.ListTile(
                    leading=ft.Icon(ft.Icons.UMBRELLA, color=ft.Colors.BLUE_200),
                    title=ft.Text("時間帯別 降水確率"),
                    subtitle=ft.Text(" / ".join(pop_str_list)),
                )
            )

        # ExpansionTile（クリックで開閉できる詳細パネル）
        exp_tile = ft.ExpansionTile(
            title=ft.Text(
                f"{sub_area_name} の詳細予報（天気・風・波・降水確率）",
                weight=ft.FontWeight.BOLD,
            ),
            subtitle=ft.Text("クリックして詳細を展開"),
            initially_expanded=(idx == 0),  # 最初の地域だけ最初から開いておく
            controls=inner_list_tiles,
        )
        detail_tiles.controls.append(
            ft.Container(
                bgcolor=ft.Colors.GREY_900,
                border_radius=10,
                content=exp_tile,
            )
        )

    except Exception as e:
      detail_tiles.controls.append(
          ft.Text(f"予報データの取得エラー: {e}", color=ft.Colors.RED)
      )

    page.update()

  # 都道府県選択ドロップダウン
  area_dropdown = ft.Dropdown(
      label="地域（都道府県）を選択",
      value="130000",  # 初期値：東京都
      options=dropdown_options,
      width=260,
      on_select=lambda e: load_forecast(e.control.value),
  )

  # 画面レイアウトの組み立て
  page.add(
      ft.Row(
          [
              ft.Column([title_text, update_time_text]),
              area_dropdown,
          ],
          alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
          wrap=True,
      ),
      ft.Divider(height=20),
      ft.Text(
          "週間・短期サマリー（ResponsiveRow）",
          size=16,
          color=ft.Colors.GREY_300,
      ),
      forecast_cards,
      ft.Divider(height=20),
      ft.Text(
          "エリア別詳細（ExpansionTile & ListTile）",
          size=16,
          color=ft.Colors.GREY_300,
      ),
      detail_tiles,
  )

  # 初回起動時に東京の天気を表示
  load_forecast("130000")


ft.run(main)