class Solution {
    public int maxProfit(int[] prices) {
        // int buy=prices[0];
        // int pos=0;

        // for(int i =1;i<prices.length;i++){
        //     if(prices[i]<buy){
        //         buy=prices[i];
        //         pos=i;
        //     }
        // }
        // if(pos==prices.length-1){
        //         return 0;
        //     }
        // int sell=prices[pos];
        // for(int i=pos;i<prices.length;i++){
        //     if(prices[i]>buy && prices[i]>sell){
        //         sell=prices[i];
        //     }
        // }
        // return sell-buy;

        // int buy=Integer.MIN_VALUE;
        // int sell=Integer.MIN_VALUE;
        // int max=0;
        // for(int i=0;i<prices.length;i++){
        //     for(int j=i+1;j<prices.length;j++){
        //         int a=prices[j]-prices[i];
        //         if(a>max){
        //             max=a;
        //             buy=prices[i];
        //             sell=prices[j];
        //         }
        //     }
        // }
        // return sell-buy;
        // int min=prices[0];
        // int min_loc=0;
        // for(int i=0;i<prices.length;i++){
        //     if(prices[i]<min){
        //         min=prices[i];
        //         min_loc=i;
        //     }
        // }
        // int max=Integer.MIN_VALUE;
        // for(int j=min_loc;j<prices.length;j++){
        //     if(prices[j]>max){
        //         max=prices[j];
        //     }
        // }
        // return max-min;
        // int price=0;
        // for(int i=0;i<prices.length-1;i++){

        //     if(prices[i]<prices[i+1]){
        //         int amt=prices[i+1]-prices[i];
        //         if(price<amt){
        //             price=amt;
        //         }
        //      }
        // }
        // return price;
        int min_so_far =prices[0];
        int profit=0;
        for(int i=1;i<prices.length;i++){
            if(prices[i]<min_so_far){
                min_so_far=prices[i];
            }
            int amt=prices[i]-min_so_far;
            if(profit<amt){
                profit=amt;
            }
        }
        return profit;
    }


}
