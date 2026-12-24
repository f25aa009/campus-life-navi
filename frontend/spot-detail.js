let isLoggedIn = false;
let currentRating = 0;
let currentSpotId = null;
let currentUser = null;

// ローカルストレージからユーザー情報を取得
function loadUserFromStorage() {
    const userData = localStorage.getItem('currentUser');
    if (userData) {
        currentUser = JSON.parse(userData);
        isLoggedIn = true;
    } else {
        currentUser = null;
        isLoggedIn = false;
    }
}

// 施設詳細をAPIから取得して表示
async function loadSpotDetails() {
    const urlParams = new URLSearchParams(window.location.search);
    currentSpotId = urlParams.get('id');

    if (!currentSpotId) {
        alert('施設IDが指定されていません');
        return;
    }

    // ログイン状態を確認してフォーム表示を制御
    loadUserFromStorage();
    if (isLoggedIn) {
        document.getElementById('loginNotice').style.display = 'none';
        document.getElementById('reviewForm').style.display = 'block';
        if (currentUser) {
            document.getElementById('reviewerName').value = currentUser.name;
            document.getElementById('reviewerName').readOnly = true;
        }
    } else {
        document.getElementById('loginNotice').style.display = 'block';
        document.getElementById('reviewForm').style.display = 'none';
    }

    try {
        // APIから施設データを取得
        const spot = await apiClient.getCampusSpot(currentSpotId);

        if (spot) {
            // HTMLに施設情報を反映
            document.getElementById('spotTitle').textContent = spot.spot_name;
            document.getElementById('spotAddress').textContent = spot.address;
            document.getElementById('spotAccess').textContent = spot.access;
            document.getElementById('spotHours').textContent = spot.business_hours;
            document.getElementById('spotPrice').textContent = spot.fee;
            document.getElementById('spotMapLink').href = spot.map_url;
            document.getElementById('spotDescription').innerHTML = `<p>${spot.description}</p>`;
            document.title = `${spot.spot_name} - キャンパスライフNAVI`;  // 平均評価を表示 const fullStars = Math.floor(spot.avg_rating); const hasHalfStar = spot.avg_rating \% 1 >= 0.5; const emptyStars = 5 - fullStars - (hasHalfStar ? 1 : 0); const starsHtml = '★'.repeat(fullStars) + (hasHalfStar ? '☆' : '') + '☆'.repeat(emptyStars); // バグ: toFixed(1)がないので小数点が多く表示される const ratingText = spot.review_count > 0 ? `${starsHtml} ${spot.avg_rating} (${spot.review_count}件の口コミ)` : '評価なし';
            document.getElementById('spotRating').textContent = ratingText;

            // 画像を表示
            const spotImage = document.getElementById('spotImage');

            // 画像ごとのクレジット情報（画像はすべてこのアプリのために作ったものなので、いまは空）
            const imageCredits = {};

            const hasCredit = !!imageCredits[spot.spot_id];
            const creditHtml = hasCredit
                ? `<div style="margin-top: 8px; font-size: 0.85em; color: #666; text-align: right; display: block; clear: both;">${imageCredits[spot.spot_id]}</div>`
                : '';

            // クレジット表記がない場合は中央揃え、ある場合は上揃え
            spotImage.style.alignItems = hasCredit ? 'flex-start' : 'center';

            spotImage.innerHTML = `
                <div style="width: 100%; text-align: center;">
                    <img src="assets/images/spots/${spot.spot_id}.jpg"
                         alt="${spot.spot_name}"
                         onerror="this.src='assets/images/placeholders/no-image.png'; this.style.maxWidth='200px'; this.style.width='auto'; this.style.display='inline-block';"
                         style="width: 100%; height: 100%; object-fit: contain; border-radius: 10px; display: block;">
                    ${creditHtml}
                </div>
            `;

            // パンくずリストの施設名も更新
            const breadcrumbSpot = document.querySelector('.breadcrumb li:last-child');
            if (breadcrumbSpot) {
                breadcrumbSpot.textContent = spot.spot_name;
            }

            // 口コミを読み込む
            await loadReviews();
        } else {
            alert('施設が見つかりませんでした');
        }
    } catch (error) {
        console.error('施設情報の取得に失敗しました:', error);
        alert('施設情報の取得に失敗しました');
    }
}

// 口コミをAPIから取得して表示
async function loadReviews() {
    if (!currentSpotId) return;

    // ログイン状態を確認（削除ボタン表示のため）
    loadUserFromStorage();

    try {
        const reviews = await apiClient.getReviews(currentSpotId);
        const reviewsList = document.querySelector('.reviews-list');

        // 既存の口コミをクリア（サンプル口コミを削除）
        reviewsList.innerHTML = '';

        if (reviews.length === 0) {
            reviewsList.innerHTML = '<p style="text-align: center; color: #999;">まだ口コミがありません。最初の口コミを投稿してください！</p>';
            return;
        }

        // 口コミを表示
        reviews.forEach(review => {
            const reviewDate = new Date(review.created_at);
            const dateStr = `${reviewDate.getFullYear()}年${reviewDate.getMonth() + 1}月${reviewDate.getDate()}日`;

            // 画像がある場合は画像HTMLを追加（クリックで拡大表示）
            const photoHtml = review.photo_filename
                ? `<div style="margin-top: 15px;">
                       <img src="assets/images/reviews/${review.photo_filename}"
                            alt="口コミ画像"
                            onclick