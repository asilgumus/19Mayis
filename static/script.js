// Sadece tek bir select elementine ihtiyacımız var
const eventSelect = document.getElementById('eventSelect'); // ID güncellendi
const submitButton = document.getElementById('submitButton');
const messageArea = document.getElementById('messageArea');
const imageResultContainer = document.getElementById('imageResultContainer');
const generatedImage = document.getElementById('generatedImage');

// Sadece eventSelect'in değerini kontrol eden fonksiyon
function checkSelectionAndEnableButton() {
    // Select elementinin value'su boş değilse butonu aktifleştir
    const eventSelected = eventSelect.value !== '';

    if (eventSelected) {
        submitButton.disabled = false;
    } else {
        submitButton.disabled = true;
    }
}

// Event select'te bir seçim değiştiğinde butonu kontrol et
eventSelect.addEventListener('change', checkSelectionAndEnableButton);
submitButton.addEventListener('click', generateImage); // Fonksiyon adı aynı kalabilir

async function generateImage() {
    const selectedEventKey = eventSelect.value; // Seçilen option'ın value'sunu al (bu backend'deki anahtar olacak)

    // Seçeneğin boş (default) değer olup olmadığını tekrar kontrol et
    if (selectedEventKey === '') {
        showMessage('error', 'Lütfen listeden bir anı seçin.'); // Mesaj güncellendi
        return;
    }

    // Butonu devre dışı bırak, mesaj alanını temizle ve bilgi mesajı göster
    submitButton.disabled = true;
    clearMessage();
    hideImage(); // Yeni görsel oluşturulurken eskiyi gizle
    // Seçilen metni mesajda göster
    showMessage('info', `"${eventSelect.options[eventSelect.selectedIndex].text}" için görsel oluşturuluyor, lütfen bekleyin...`);


    const data = {
        event_key: selectedEventKey // Backend'in beklediği anahtar ve value
    };

    try {
        // Veriyi sunucuya POST isteği ile gönder
        // Endpoint '/generate-image'
        const response = await fetch('/generate-image', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json' // JSON veri gönderiyoruz
            },
            body: JSON.stringify(data), // Olay anahtarını JSON olarak gönder
        });

        if (response.ok) {
            // Başarılı yanıt geldiyse, yanıt doğrudan görselin binary datasıdır
            const imageBlob = await response.blob(); // Yanıtı Blob olarak al

            // Blobu göstermek için bir URL oluştur
            const imageUrl = URL.createObjectURL(imageBlob);

            // Görseli img elementine yükle ve göster
            generatedImage.src = imageUrl;
            showImage(); // Görseli göster
            // Başarılı görsel oluşturulduğunda mesaj alanı temizle (veya başarı mesajı gösterebilirsiniz)
            // clearMessage(); // Opsiyonel: Başarı mesajı göstermeyeceksek temizle
            // showMessage('success', 'Görsel başarıyla oluşturuldu!'); // Başarı mesajı göster
            // messageArea.style.textAlign = 'center'; // Başarı mesajını ortala


        } else {
            // Başarısız yanıt geldiyse (örn: 400, 500 hataları)
            // Hata mesajı backend tarafından JSON olarak gelmeli
            const errorData = await response.json();
            const errorMessage = errorData.error || `Görsel oluşturulurken bir hata oluştu. Sunucu Durumu: ${response.status}`;
            showMessage('error', `Bir hata oluştu: ${errorMessage}`);
            hideImage(); // Hata durumunda görseli gizle
        }

    } catch (error) {
        // Ağ hatası veya fetch sırasında başka bir hata oluşursa
        console.error('Görsel oluşturma isteği hatası:', error);
        showMessage('error', `İstek gönderilirken bir hata oluştu: ${error.message}`);
        hideImage(); // Hata durumunda görseli gizle
    } finally {
        // İstek tamamlandığında (başarılı veya hatalı) butonu tekrar aktifleştir
        submitButton.disabled = false;
        // Seçim hala geçerliyse buton etkin kalmalı (genellikle evet)
        checkSelectionAndEnableButton();
    }
}

// Mesaj gösterme fonksiyonu
function showMessage(type, message) {
    // Görsel gösteriliyorsa gizle
    if (imageResultContainer.style.display !== 'none') {
        hideImage();
    }
    messageArea.innerHTML = message;
    messageArea.className = `message-area ${type}`;
    messageArea.style.display = 'block'; // Mesaj alanını göster
    // Başarı mesajını da sola hizalı yapalım, error/info gibi
    messageArea.style.textAlign = 'left';
}

// Mesaj temizleme fonksiyonu
function clearMessage() {
    messageArea.innerHTML = '';
    messageArea.className = 'message-area';
    messageArea.style.display = 'none'; // Mesaj alanını gizle
    messageArea.style.textAlign = 'left'; // Temizlerken hizalamayı sıfırla
}

// Görseli gösterme fonksiyonu
function showImage() {
     clearMessage(); // Görseli gösterirken mesajı temizle
     imageResultContainer.style.display = 'block'; // Görsel container'ını göster
     generatedImage.style.display = 'block'; // Görseli göster
}

// Görseli gizleme fonksiyonu
function hideImage() {
    generatedImage.src = '#'; // Görsel kaynağını temizle
    generatedImage.style.display = 'none'; // Görseli gizle
    imageResultContainer.style.display = 'none'; // Görsel container'ını gizle
}


// Formu başlangıç durumuna getirme fonksiyonu
function resetForm() {
    eventSelect.selectedIndex = 0; // Select box'ı ilk (boş) seçeneğe getir
    submitButton.disabled = true; // Butonu devre dışı bırak
    clearMessage(); // Mesajları temizle
    hideImage(); // Görseli gizle
}

// Sayfa yüklendiğinde formu sıfırla ve butonu başlangıçta devre dışı bırak
document.addEventListener('DOMContentLoaded', () => {
    resetForm(); // Sayfa yüklendiğinde formu sıfırla
    // checkSelectionAndEnableButton() resetForm içinde çağrılıyor, tekrar gerek yok
});