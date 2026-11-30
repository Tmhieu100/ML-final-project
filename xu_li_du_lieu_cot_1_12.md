# Xử lý dữ liệu lần 2 — Các cột 1 đến 12 (TH)

Tài liệu tổng hợp phương án dọn giá trị lạ, rút gọn tên danh mục, đánh giá ưu/nhược điểm và mã hóa (encoding) cho **12 cột đầu tiên** trong `filtered_data.csv` (16.050 dòng), phục vụ trực quan hóa và huấn luyện mô hình phân loại thu nhập.

---

## 1. Dọn giá trị lạ, chuẩn hóa tên ngắn gọn & gom nhóm tần suất thấp (cột 1–12)

| # | Cột | Giá trị lạ / vấn đề thực tế | Chuẩn hóa & đặt tên ngắn gọn |
| :---: | :--- | :--- | :--- |
| 1 | `Age` | Chuỗi dài (`25-34 years old`, `65 years or older`) | `18-24y`, `25-34y`, `35-44y`, `45-54y`, `55-64y`, `65+y` |
| 2 | `EdLevel` | Tên bằng cấp dài, có `Other (please specify):` (122 dòng) và `10` NaN | Rút gọn thành `Primary`, `Secondary`, `SomeCollege`, `Associate`, `Bachelor`, `Master`, `Professional`, `Other` (giữ `NaN` để xử lý sau split) |
| 3 | `WorkExp` | Số thực (`0.0` đến `53.0`), `0` NaN | Giữ dạng số (`float64`), chuẩn hóa số sau khi chia train/test |
| 4 | `YearsCode` | Số thực (`1.0` đến `60.0`), `39` NaN | Giữ dạng số (`float64`), xử lý `NaN` & chuẩn hóa số sau khi chia train/test |
| 5 | `DevType` | 31 vai trò, nhiều nhóm hiếm `< 1%` và `Other (please specify):` (248 dòng) | Rút gọn tên vai trò (`FullStack`, `BackEnd`, `Architect`, `Desktop`, `FrontEnd`, `Embedded`, `Mobile`, `EngManager`, `DevOps`, `DataEng`, `AIML`, `DataSci`, `CloudInfra`); gom các nhóm `< 1%` và `Other (please specify):` thành `Other` |
| 6 | `OrgSize` | Chuỗi dài, có `I don’t know` (183 dòng), `Just me - I am a freelancer...` (60 dòng) và `10` NaN | Rút gọn quy mô: `Solo` (`Just me...`), `<20emp`, `20-99emp`, `100-499emp`, `500-999emp`, `1k-4999emp`, `5k-9999emp`, `10k+emp`; chuyển `I don’t know` thành `Unknown` (giữ `NaN` để xử lý sau split) |
| 7 | `ICorPM` | 2 giá trị + `223` NaN | Rút gọn thành `IC` (`Individual contributor`) và `PM` (`People manager`); giữ `NaN` xử lý sau split |
| 8 | `RemoteWork` | Chuỗi dài mô tả hybrid/linh hoạt + `75` NaN | Rút gọn: `Remote`, `HybridFlex` (`Hybrid (some in-person, leans heavy to flexibility)`), `HybridOffice` (`Hybrid (some remote, leans heavy to in-person)`), `Flexible` (`Your choice...`), `InPerson`; giữ `NaN` xử lý sau split |
| 9 | `PurchaseInfluence` | Câu mô tả rất dài + `24` NaN | Rút gọn: `No`, `EndorsedNoBuy` (`...not purchased...`), `EndorsedOSS` (`...open-source...`), `InfluencedTeam` (`...more than five colleagues...`), `InfluencedMajor` (`...substantial addition...`); giữ `NaN` xử lý sau split |
| 10 | `Industry` | 15 giá trị, có `Other:` (1.252 dòng), các ngành nhỏ ~1.6–2.5% và `20` NaN | Rút gọn tên ngành (`SoftwareDev`, `Fintech`, `IT_Telecom`, `Healthcare`, `Banking_Finance`, `Manufacturing`, `Government`, `Retail_Consumer`, `Transport_Supply`, `Media_Ads`, `Energy`); gom `Other:` và nhóm `< 2%` thành `Other`, giữ `NaN` xử lý sau split |
| 11 | `ToolCountWork` | Số thực (`0.0` đến `50.0`), `2.379` NaN | Giữ dạng số (`float64`), xử lý `NaN` & chuẩn hóa số sau khi chia train/test |
| 12 | `Country` | 146 quốc gia, lệch mạnh (`United States...` 23.6%, `Germany` 9.4%, `UK` 6.8%, còn lại nhiều nước chỉ 1–50 dòng) | Chuẩn hóa tên ngắn (`US`, `Germany`, `UK`, `India`, `France`, `Canada`, `Netherlands`, `Brazil`, `Spain`, `Australia`, `Italy`, `Ukraine`, `Sweden`, `Poland`, `Switzerland` — top 15); gom phần còn lại vào `Other` |

---

## 2. Đề xuất xử lý giá trị lạ & đánh giá ưu / nhược điểm

### a. Gom nhóm tần suất thấp thành `Other` (`DevType`, `Country`, `Industry`)
* **Cách làm:** Giữ lại các nhóm có tỷ lệ xuất hiện đủ lớn (ví dụ `>= 1%` với `DevType`, `>= 2%` với `Industry`, top 15 quốc gia với `Country`), các nhóm lẻ tẻ và mục `Other (please specify):` / `Other:` gộp chung thành `Other`.
* **Ưu điểm:**
  * Giảm đáng kể số chiều sau khi One-Hot Encoding, tránh sinh ra hàng trăm cột thưa (chỉ có 1–5 mẫu dương).
  * Giảm nguy cơ overfitting cho các mô hình tuyến tính (Softmax) và Naive Bayes.
  * Biểu đồ trực quan gọn gàng, dễ đọc nhãn trên trục.
* **Nhược điểm:**
  * Mất thông tin chi tiết của các quốc gia hoặc vai trò chuyên biệt ít người làm (ví dụ không tách riêng được `Vietnam` hay `Cybersecurity` khi đã gộp vào `Other`).

### b. Tách `Unknown` cho `OrgSize = "I don’t know"` thay vì coi là `NaN`
* **Cách làm:** Đổi `"I don’t know"` thành `"Unknown"`, còn các ô trống thực sự (`NaN`) giữ nguyên để xử lý thống kê sau bước chia train/test.
* **Ưu điểm:** Phân biệt được giữa người cố ý chọn "không rõ quy mô công ty" (thường gặp ở nhân sự mới hoặc công ty đa quốc gia) với người bỏ qua câu hỏi.
* **Nhược điểm:** Phát sinh thêm 1 trạng thái không có thứ tự trong biến `OrgSize`.

### c. Không fit bộ đếm tần suất / encoder / scaler trước khi chia train/test
* **Cách làm:** Các bước đổi tên tĩnh (mapping chuỗi dài sang chuỗi ngắn) thực hiện trước, nhưng việc xác định danh sách `top_n` quốc gia (nếu lấy theo tần suất), điền `NaN` (`EdLevel`, `YearsCode`, `OrgSize`, `ICorPM`, `RemoteWork`, `PurchaseInfluence`, `Industry`, `ToolCountWork`) và chuẩn hóa số chỉ `fit` trên tập `train` rồi `transform` sang `test`.
* **Ưu điểm:** Tránh tuyệt đối rò rỉ dữ liệu (data leakage) từ tập kiểm tra vào tập huấn luyện.
* **Nhược điểm:** Cần thống nhất thứ tự chạy code giữa các thành viên (`TH`, `PVTA`, `TA`).

---

## 3. Phương pháp Encode & giải thích lý do

| Nhóm cột | Phương pháp Encode | Lý do lựa chọn |
| :--- | :--- | :--- |
| `Age`, `PurchaseInfluence` | **Ordinal Encoding** | Các mức giá trị có quan hệ thứ tự tăng dần tự nhiên (tuổi tăng dần; mức độ ảnh hưởng quyết định mua sắm công nghệ tăng từ `No` $\rightarrow$ `InfluencedMajor`). Mã hóa số nguyên giữ được thông tin thứ bậc mà chỉ tốn 1 cột. |
| `EdLevel`, `OrgSize` | **Ordinal Encoding** (kèm xử lý riêng `Other` / `Solo` / `Unknown`) | Bậc học vấn (`Primary` $\rightarrow$ `Professional`) và quy mô nhân sự (`<20emp` $\rightarrow$ `10k+emp`) đều có thứ tự tuyến tính rõ ràng. Với các nhãn không nằm trên trục thứ tự (`Other`, `Solo`, `Unknown`), có thể gán mã riêng (ví dụ `0` hoặc `-1`) hoặc tách thêm cột cờ nhị phân (`is_other` / `is_unknown`) để mô hình không hiểu nhầm thứ bậc. |
| `ICorPM`, `RemoteWork`, `DevType_clean`, `Industry_clean`, `Country_clean` | **One-Hot Encoding** | Đây là các biến định danh (nominal), giữa các giá trị không tồn tại quan hệ lớn hơn hay nhỏ hơn. Dùng One-Hot tránh áp đặt thứ tự giả tạo lên mô hình; sau khi đã rút gọn tên và gom nhóm `Other`, số lượng cột sinh ra hoàn toàn kiểm soát được. |
| `WorkExp`, `YearsCode`, `ToolCountWork` | **Giữ nguyên dạng số + RobustScaler / StandardScaler** (fit trên `train`) | Là các biến số thực/số đếm mang ý nghĩa định lượng trực tiếp. `RobustScaler` (dùng trung vị và IQR) hoặc `StandardScaler` giúp đưa các biến về cùng thang đo trước khi huấn luyện Softmax / SVM, đồng thời hạn chế ảnh hưởng của đuôi phân phối lệch ở `ToolCountWork`. |

---

## 4. Code Python chuẩn hóa & kiểm tra cột 1–12

```python
import pandas as pd


def clean_cols_1_12(data: pd.DataFrame) -> pd.DataFrame:
    """Chuẩn hóa tên ngắn gọn và gom nhóm tần suất thấp cho các cột 1–12."""
    out = data.copy()

    # 1. Age
    age_map = {
        "18-24 years old": "18-24y",
        "25-34 years old": "25-34y",
        "35-44 years old": "35-44y",
        "45-54 years old": "45-54y",
        "55-64 years old": "55-64y",
        "65 years or older": "65+y",
    }
    out["Age"] = out["Age"].map(age_map)

    # 2. EdLevel (giữ NaN để xử lý sau chia train/test)
    ed_map = {
        "Primary/elementary school": "Primary",
        "Secondary school (e.g. American high school, German Realschule or Gymnasium, etc.)": "Secondary",
        "Some college/university study without earning a degree": "SomeCollege",
        "Associate degree (A.A., A.S., etc.)": "Associate",
        "Bachelor’s degree (B.A., B.S., B.Eng., etc.)": "Bachelor",
        "Master’s degree (M.A., M.S., M.Eng., MBA, etc.)": "Master",
        "Professional degree (JD, MD, Ph.D, Ed.D, etc.)": "Professional",
        "Other (please specify):": "Other",
    }
    out["EdLevel"] = out["EdLevel"].map(ed_map)

    # 3, 4, 11. Các cột số
    for num_col in ["WorkExp", "YearsCode", "ToolCountWork"]:
        out[num_col] = pd.to_numeric(out[num_col], errors="coerce")

    # 5. DevType (giữ các vai trò >= 1%, còn lại gom thành 'Other')
    dev_map = {
        "Developer, full-stack": "FullStack",
        "Developer, back-end": "BackEnd",
        "Architect, software or solutions": "Architect",
        "Developer, desktop or enterprise applications": "Desktop",
        "Developer, front-end": "FrontEnd",
        "Developer, embedded applications or devices": "Embedded",
        "Developer, mobile": "Mobile",
        "Engineering manager": "EngManager",
        "DevOps engineer or professional": "DevOps",
        "Data engineer": "DataEng",
        "AI/ML engineer": "AIML",
        "Data scientist": "DataSci",
        "Cloud infrastructure engineer": "CloudInfra",
    }
    out["DevType"] = out["DevType"].map(dev_map).fillna("Other")

    # 6. OrgSize (giữ NaN, đổi 'I don’t know' -> 'Unknown')
    org_map = {
        "Just me - I am a freelancer, sole proprietor, etc.": "Solo",
        "Less than 20 employees": "<20emp",
        "20 to 99 employees": "20-99emp",
        "100 to 499 employees": "100-499emp",
        "500 to 999 employees": "500-999emp",
        "1,000 to 4,999 employees": "1k-4999emp",
        "5,000 to 9,999 employees": "5k-9999emp",
        "10,000 or more employees": "10k+emp",
        "I don’t know": "Unknown",
    }
    out["OrgSize"] = out["OrgSize"].map(org_map)

    # 7. ICorPM (giữ NaN)
    ic_map = {
        "Individual contributor": "IC",
        "People manager": "PM",
    }
    out["ICorPM"] = out["ICorPM"].map(ic_map)

    # 8. RemoteWork (giữ NaN)
    remote_map = {
        "Remote": "Remote",
        "Hybrid (some in-person, leans heavy to flexibility)": "HybridFlex",
        "Hybrid (some remote, leans heavy to in-person)": "HybridOffice",
        "Your choice (very flexible, you can come in when you want or just as needed)": "Flexible",
        "In-person": "InPerson",
    }
    out["RemoteWork"] = out["RemoteWork"].map(remote_map)

    # 9. PurchaseInfluence (giữ NaN)
    pi_map = {
        "No": "No",
        "Yes, I endorsed a tool that was ultimately not purchased or used at my organization": "EndorsedNoBuy",
        "Yes, I endorsed a tool that was open-source and is currently used by more than just myself but no purchase was made": "EndorsedOSS",
        "Yes, I influenced the purchase of a tool that more than five colleagues use but it is not a substantial addition to the tech stack": "InfluencedTeam",
        "Yes, I influenced the purchase of a substantial addition to the tech stack": "InfluencedMajor",
    }
    out["PurchaseInfluence"] = out["PurchaseInfluence"].map(pi_map)

    # 10. Industry (giữ NaN, gom nhóm < 2% và 'Other:' thành 'Other')
    ind_map = {
        "Software Development": "SoftwareDev",
        "Fintech": "Fintech",
        "Internet, Telecomm or Information Services": "IT_Telecom",
        "Healthcare": "Healthcare",
        "Banking/Financial Services": "Banking_Finance",
        "Manufacturing": "Manufacturing",
        "Government": "Government",
        "Retail and Consumer Services": "Retail_Consumer",
        "Transportation, or Supply Chain": "Transport_Supply",
        "Media & Advertising Services": "Media_Ads",
        "Energy": "Energy",
    }
    out["Industry"] = out["Industry"].where(
        out["Industry"].isna(), out["Industry"].map(ind_map).fillna("Other")
    )

    # 12. Country (rút gọn tên & giữ top 15 quốc gia phổ biến, còn lại -> 'Other')
    country_map = {
        "United States of America": "US",
        "Germany": "Germany",
        "United Kingdom of Great Britain and Northern Ireland": "UK",
        "India": "India",
        "France": "France",
        "Canada": "Canada",
        "Netherlands": "Netherlands",
        "Brazil": "Brazil",
        "Spain": "Spain",
        "Australia": "Australia",
        "Italy": "Italy",
        "Ukraine": "Ukraine",
        "Sweden": "Sweden",
        "Poland": "Poland",
        "Switzerland": "Switzerland",
    }
    out["Country"] = out["Country"].map(country_map).fillna("Other")

    return out


if __name__ == "__main__":
    df = pd.read_csv("./src/datasets/filtered_data.csv", low_memory=False)
    df_clean = clean_cols_1_12(df)
    print("Hoàn tất chuẩn hóa cột 1–12:", df_clean.shape)
```